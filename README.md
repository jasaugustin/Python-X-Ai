# 🤖 AI Health Chatbot

A conversational AI chatbot that suggests possible conditions based on user-described symptoms using **Python**, **Pandas**, and **RapidFuzz**.  

⚠️ **Disclaimer:** This project is for educational purposes only. Always consult a healthcare professional for medical advice.

---

## Features

- Handles free-text symptom input (e.g., "I feel very tired and faint")  
- Expands synonyms for more flexible matching  
- Fuzzy symptom matching with RapidFuzz  
- Ranks top 3 conditions with description and suggested treatment  
- Interactive CLI chatbot  
- Modular, testable code with logging and preprocessing  

---

## Development Phases

This project was developed iteratively in **four phases**, showing the progression from a simple prototype to a robust, data-driven chatbot.

### **Phase 1 – Rule-Based Prototype**
- Hardcoded symptom synonyms and responses  
- Regex matching for exact keywords
  
 ```python
 symptom_synonyms = {"headache": ["headache", "migraine"]}
 def get_response(user_input):
     for symptom, synonyms in symptom_synonyms.items():
         if any(s in user_input.lower() for s in synonyms):
             return f"Possible cause for {symptom}..."
     return "I'm not sure."
```
### **Phase 2 – Synonym Expansion**
- Expanded user input with synonym lists to improve flexibility.
- Imported Diseases_Symptoms.csv dataset
- Exact string matching using regex
- Top-3 ranking by matched symptom count

```python
import pandas as pd
import re

df = pd.read_csv("Diseases_Symptoms.csv")
for _, row in df.iterrows():
    symptoms = [s.strip().lower() for s in row["Symptoms"].split(",")]
    match_count = sum(1 for symptom in symptoms if re.search(rf"\b{re.escape(symptom)}\b", user_input.lower()))
    if match_count > 0:
        # store results and suggest treatment
```
### **Phase 3 – CSV-Driven Data**  
- Added preprocessing: lowercase, punctuation removal, stop phrases
- Expanded synonyms for flexible matching
- Results sorted by match count and percentage

```python
STOP_PHRASES = {"i feel", "i am", "feeling", "have"}
SYNONYMS = {"tired": ["fatigue", "exhaustion"], "weak": ["malaise", "weakness"]}

def preprocess_input(user_input):
    text = user_input.lower()
    for phrase in STOP_PHRASES:
        text = text.replace(phrase, "")
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def expand_symptoms(user_input):
    words = user_input.split()
    expanded = set(words)
    for w in words:
        expanded.update(SYNONYMS.get(w, []))
    return list(expanded)
```

### **Phase 4 – Fuzzy Matching Engine**  
 - Uses RapidFuzz for fuzzy token matching (handles typos and multi-word symptoms)
 - Modular design (chatbot/core.py, chatbot/interface.py)
 - Logging for debugging and maintainability
 - Command-line entry point (run.py)

```python
from rapidfuzz import fuzz

def match_symptoms(user_symptoms, csv_symptoms):
    matched = set()
    for u in user_symptoms:
        for s in csv_symptoms:
            threshold = 85 if len(u) <= 4 else 75
            if fuzz.token_set_ratio(u, s) >= threshold:
                matched.add(s)
    return matched

def get_response(user_input):
    cleaned_input = preprocess_input(user_input)
    user_symptoms = expand_symptoms(cleaned_input)
    results = []
    for _, row in df.iterrows():
        csv_symptoms = set(row["Symptoms"])
        matched = match_symptoms(user_symptoms, csv_symptoms)
        if matched:
            results.append({"name": row["Name"], "matched_symptoms": matched})
    # sort, display top 3, and suggest treatments
```
The final version (in `chatbot/`) combines **all improvements** into a modular, testable design.
