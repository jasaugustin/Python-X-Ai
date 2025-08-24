# chatbot.py

import re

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

    # Check for keywords in input
    for symptom, reply in responses.items():
        if re.search(rf"\b{symptom}\b", user_input):
            return reply
    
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
