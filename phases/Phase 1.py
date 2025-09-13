import re

# Synonyms for symptoms
symptom_synonyms = {
    "headache": ["headache", "head pain", "migraine", "aching head", "head throbbing"],
    "temperature": ["temperature", "fever", "high temp", "raised temperature", "hot body"],
    "cough": ["cough", "coughing", "dry cough", "wet cough", "hacking cough"],
    "stomach pain": ["stomach pain", "belly ache", "abdominal pain", "tummy ache", "cramps"],
}

# Define rule-based responses
responses = {
    "headache": "Possible causes: dehydration, stress, flu, or lack of sleep.",
    "temperature": "This could be a sign of infection. Stay hydrated and rest.",
    "cough": "A cough might be due to allergies, a cold, or respiratory infection.",
    "stomach pain": "This could be indigestion, food poisoning, or other issues.",
    "no match": "I'm not sure. Please consult a medical professional for advice."
}

def get_response(user_input):
    user_input = user_input.lower()

    # Check for synonyms in the input
    for symptom, synonyms in symptom_synonyms.items():
        for synonym in synonyms:
            if re.search(rf"\b{re.escape(synonym)}\b", user_input):
                return responses[symptom]
    
    # Fallback if no match
    return responses["no match"]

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
