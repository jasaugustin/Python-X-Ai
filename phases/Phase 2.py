import pandas as pd
import re

# Load the conditions database
df = pd.read_csv("Diseases_Symptoms.csv")  

def get_response(user_input):
    user_input = user_input.lower()
    results = []

    for _, row in df.iterrows():
        symptoms = [s.strip().lower() for s in row["Symptoms"].split(",")]
        
        match_count = 0
        for symptom in symptoms:
            if re.search(rf"\b{re.escape(symptom)}\b", user_input):
                match_count += 1

        if match_count > 0:
            results.append({
                "name": row["Name"],
                "match_count": match_count,
                "total_symptoms": len(symptoms),
                "treatments": row["Treatments"]
            })

    if not results:
        return "I'm not sure. Please consult a medical professional for advice."

    # Sort by highest matches, then by coverage ratio
    results = sorted(results, key=lambda x: (-x["match_count"], x["total_symptoms"]))

    # Take top 3 possible conditions
    top_results = results[:3]

    response_lines = ["Here are the possible conditions I found:"]
    for i, res in enumerate(top_results, start=1):
        response_lines.append(
            f"{i}. {res['name']} → {res['match_count']} symptoms matched"
        )

    # Best match (first one) → suggest treatments
    best = top_results[0]
    response_lines.append(
        f"\n💡 Suggested treatment for {best['name']}: {best['treatments']}"
    )

    return "\n".join(response_lines)


# Chat loop
print("🤖 AI Health Chatbot (type 'quit' to exit)")
print("Hi! What are your symptoms?")
while True:
    user_input = input("You: ")
    if user_input.lower() in ["quit", "exit"]:
        print("Bot: Take care! Goodbye 👋")
        break
    response = get_response(user_input)
    print("Bot:", response)
