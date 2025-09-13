# chatbot/core.py

import pandas as pd
from rapidfuzz import fuzz
import re
from typing import List, Dict, Set
from chatbot.synonyms import SYNONYMS, STOP_PHRASES

# Load and normalize CSV
df = pd.read_csv("Diseases_Symptoms.csv")

def normalize_symptoms(symptom_str: str) -> List[str]:
    return sorted({s.strip().lower() for s in symptom_str.split(",") if s.strip()})

df["Symptoms"] = df["Symptoms"].apply(normalize_symptoms)

# --- Preprocessing ---
def preprocess_input(user_input: str) -> str:
    text = user_input.lower()
    for phrase in STOP_PHRASES:
        text = text.replace(phrase, "")
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def expand_symptoms(user_input: str) -> List[str]:
    if not user_input:
        return []
    words = [w.strip() for w in user_input.replace(",", " ").split()]
    expanded = set(words)
    for w in words:
        expanded.update(SYNONYMS.get(w, []))
    return [s.lower().strip() for s in expanded if s]

# --- Symptom Matching ---
def match_symptoms(user_symptoms: List[str], csv_symptoms: Set[str]) -> Set[str]:
    matched = set()
    for u in user_symptoms:
        for s in csv_symptoms:
            threshold = 85 if len(u) <= 4 else 75
            if fuzz.token_set_ratio(u, s) >= threshold:
                matched.add(s)
    return matched

# --- Response Generation ---
def get_response(user_input: str, debug: bool = False) -> str:
    cleaned_input = preprocess_input(user_input)
    user_symptoms = expand_symptoms(cleaned_input)

    if not user_symptoms:
        return "❗ I couldn’t detect any symptoms. Can you describe them differently?"

    results = []
    for _, row in df.iterrows():
        csv_symptoms = set(row["Symptoms"])
        matched = match_symptoms(user_symptoms, csv_symptoms)
        if matched:
            results.append({
                "name": row["Name"],
                "description": row["Description"],
                "treatments": row["Treatments"],
                "match_count": len(matched),
                "match_percentage": len(matched)/len(csv_symptoms),
                "matched_symptoms": matched
            })

    if not results:
        return "🤔 I couldn’t find a good match. Please consult a medical professional."

    results.sort(key=lambda x: (-x["match_percentage"], -x["match_count"]))
    top_results = results[:3]
    get_response.last_top_results = top_results  # Save for follow-up

    response_lines = ["Here are the possible conditions I found:"]
    for i, res in enumerate(top_results, start=1):
        response_lines.append(
            f"{i}. {res['name']} → {res['match_count']} symptoms matched ({res['match_percentage']:.0%})"
        )
        if debug:
            response_lines.append(f"   Matched: {', '.join(res['matched_symptoms'])}")

    best = top_results[0]
    response_lines.append(f"\n📖 About {best['name']}: {best['description']}")
    response_lines.append(f"💡 Suggested treatment: {best['treatments']}")

    if len(top_results) > 1:
        response_lines.append("\nDo you want the descriptions for matches 2 and 3? (yes/no)")

    return "\n".join(response_lines)
