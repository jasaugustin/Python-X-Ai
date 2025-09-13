import pandas as pd
from rapidfuzz import fuzz
import re

# Load CSV
df = pd.read_csv("Diseases_Symptoms.csv")

# Normalize CSV symptoms
def normalize_symptoms(symptom_str):
    return list({s.strip().lower() for s in symptom_str.split(",") if s.strip()})

df["Symptoms"] = df["Symptoms"].apply(normalize_symptoms)

# Synonyms map
synonyms = {
    "tired": ["fatigue", "exhaustion"],
    "sick": ["nausea", "vomiting"],
    "faint": ["dizziness", "lightheadedness"],
    "weak": ["malaise", "weakness"],
    "short of breath": ["shortness of breath", "breathlessness"]
}

stop_phrases = {"i feel", "i am", "feeling", "have", "got", "very", "really", "just"}

def preprocess_input(user_input: str) -> str:
    text = user_input.lower()
    for phrase in stop_phrases:
        text = text.replace(phrase, "")
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def expand_symptoms(user_input: str) -> list[str]:
    words = [w.strip() for w in user_input.replace(",", " ").split()]
    expanded = set(words)
    for w in words:
        expanded.update(synonyms.get(w, []))
    return [s.lower().strip() for s in expanded]

def get_response(user_input: str, debug: bool=False) -> str:
    user_symptoms = expand_symptoms(preprocess_input(user_input))

    results = []
    for _, row in df.iterrows():
        csv_symptoms = set(row["Symptoms"])
        matched_symptoms = set()

        for user_symptom in user_symptoms:
            for symptom in csv_symptoms:
                # Use token_set_ratio for better multi-word matching
                threshold = 85 if len(user_symptom) <= 4 else 75
                if fuzz.token_set_ratio(user_symptom, symptom) >= threshold:
                    matched_symptoms.add(symptom)

        if matched_symptoms:
            match_count = len(matched_symptoms)
            match_percentage = match_count / len(csv_symptoms)
            results.append({
                "name": row["Name"],
                "description": row["Description"],
                "treatments": row["Treatments"],
                "match_count": match_count,
                "match_percentage": match_percentage,
                "matched_symptoms": matched_symptoms
            })

    if not results:
        return "I'm not sure. Please consult a medical professional."

    results.sort(key=lambda x: (-x["match_percentage"], -x["match_count"]))
    top_results = results[:3]

    # Save top results for follow-up
    get_response.last_top_results = top_results

    response_lines = ["Here are the possible conditions I found:"]
    for i, res in enumerate(top_results, start=1):
        response_lines.append(
            f"{i}. {res['name']} → {res['match_count']} symptoms matched ({res['match_percentage']:.0%})"
        )
        if debug:
            response_lines.append(f"   Matched: {', '.join(res['matched_symptoms'])}")

    # Show top match description only
    best = top_results[0]
    response_lines.append(f"\n📖 About {best['name']}: {best['description']}")
    response_lines.append(f"💡 Suggested treatment: {best['treatments']}")

    if len(top_results) > 1:
        response_lines.append("\nDo you want the descriptions for matches 2 and 3? (yes/no)")

    return "\n".join(response_lines)

# --- Chat loop ---
print("🤖 AI Health Chatbot (type 'quit' to exit)")
print("Hi! What are your symptoms?")
top_results_memory = []

while True:
    user_input = input("You: ").strip()
    if user_input.lower() in ["quit", "exit"]:
        print("Bot: Take care! Goodbye 👋")
        break

    if user_input.lower() in ["yes", "y"] and top_results_memory:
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
