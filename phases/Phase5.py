import pandas as pd
from rapidfuzz import fuzz
import re
import logging
from typing import List, Dict, Set, Optional

# Configure logging for better debugging in production
logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")

# --- Load & preprocess data ---
df = pd.read_csv("Diseases_Symptoms.csv")

def normalize_symptoms(symptom_str: str) -> List[str]:
    """
    Normalize a comma-separated string of symptoms into a cleaned list.
    Removes duplicates, trims whitespace, and lowers case.
    """
    return sorted({s.strip().lower() for s in symptom_str.split(",") if s.strip()})

df["Symptoms"] = df["Symptoms"].apply(normalize_symptoms)

# --- Synonyms & preprocessing ---
SYNONYMS: Dict[str, List[str]] = {
    "tired": ["fatigue", "exhaustion"],
    "sick": ["nausea", "vomiting"],
    "faint": ["dizziness", "lightheadedness"],
    "weak": ["malaise", "weakness"],
    "short of breath": ["shortness of breath", "breathlessness"],
}

STOP_PHRASES: Set[str] = {
    "i feel", "i am", "feeling", "have", "got", "very", "really", "just"
}

def preprocess_input(user_input: str) -> str:
    """
    Lowercase and clean user input, removing stop phrases and punctuation.
    """
    text = user_input.lower()
    for phrase in STOP_PHRASES:
        text = text.replace(phrase, "")
    text = re.sub(r"[^a-z\s]", " ", text)  # remove non-alphabetic
    return re.sub(r"\s+", " ", text).strip()

def expand_symptoms(user_input: str) -> List[str]:
    """
    Expand user symptoms with synonyms and variations.
    """
    if not user_input:
        return []
    words = [w.strip() for w in user_input.replace(",", " ").split()]
    expanded = set(words)
    for w in words:
        expanded.update(SYNONYMS.get(w, []))
    return [s.lower().strip() for s in expanded if s]

# --- Core ---
def match_symptoms(user_symptoms: List[str], csv_symptoms: Set[str]) -> Set[str]:
    """
    Match user symptoms against disease symptoms using fuzzy matching.
    """
    matched = set()
    for user_symptom in user_symptoms:
        for symptom in csv_symptoms:
            threshold = 85 if len(user_symptom) <= 4 else 75
            if fuzz.token_set_ratio(user_symptom, symptom) >= threshold:
                matched.add(symptom)
    return matched

def get_response(user_input: str, debug: bool = False) -> str:
    """
    Generate a chatbot response based on user input symptoms.
    """
    cleaned_input = preprocess_input(user_input)
    user_symptoms = expand_symptoms(cleaned_input)

    if not user_symptoms:
        return "❗ I couldn’t detect any symptoms. Can you describe them differently?"

    results = []
    for _, row in df.iterrows():
        csv_symptoms = set(row["Symptoms"])
        matched_symptoms = match_symptoms(user_symptoms, csv_symptoms)

        if matched_symptoms:
            match_count = len(matched_symptoms)
            match_percentage = match_count / len(csv_symptoms)
            results.append({
                "name": row["Name"],
                "description": row["Description"],
                "treatments": row["Treatments"],
                "match_count": match_count,
                "match_percentage": match_percentage,
                "matched_symptoms": matched_symptoms,
            })

    if not results:
        return "🤔 I couldn’t find a good match. Please consult a medical professional."

    results.sort(key=lambda x: (-x["match_percentage"], -x["match_count"]))
    top_results = results[:3]
    get_response.last_top_results = top_results  # Save for follow-up

    # Build response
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

# --- Chat loop ---
def run_chatbot():
    """
    Run the health chatbot in a simple command-line loop.
    """
    print("🤖 AI Health Chatbot (type 'quit' to exit)")
    print("Hi! What are your symptoms?")
    top_results_memory: List[Dict] = []

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"quit", "exit"}:
            print("Bot: Take care! Goodbye 👋")
            break

        if user_input.lower() in {"yes", "y"} and top_results_memory:
            for res in top_results_memory[1:]:
                print(f"\n📖 About {res['name']}: {res['description']}")
                print(f"💡 Suggested treatment: {res['treatments']}")
            top_results_memory = []
            continue

        response = get_response(user_input)
        print("Bot:", response)

        if hasattr(get_response, "last_top_results") and len(get_response.last_top_results) > 1:
            top_results_memory = get_response.last_top_results
        else:
            top_results_memory = []

if __name__ == "__main__":
    run_chatbot()
