# chatbot/synonyms.py

# Synonyms for symptoms
SYNONYMS = {
    "tired": ["fatigue", "exhaustion"],
    "sick": ["nausea", "vomiting"],
    "faint": ["dizziness", "lightheadedness"],
    "weak": ["malaise", "weakness"],
    "short of breath": ["shortness of breath", "breathlessness"],
    "headache": ["head pain", "migraine", "throbbing head"],
    "cough": ["coughing", "dry cough", "wet cough", "hacking cough"],
    "temperature": ["fever", "high temp", "raised temperature", "hot body"],
    "stomach pain": ["belly ache", "abdominal pain", "tummy ache", "cramps"],
    # Add more as needed
}

# Common phrases to ignore in input
STOP_PHRASES = {"i feel", "i am", "feeling", "have", "got", "very", "really", "just"}
