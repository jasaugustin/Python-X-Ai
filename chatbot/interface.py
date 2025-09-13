# chatbot/interface.py

from chatbot.core import get_response

def cli_chatbot():
    """Command-line interface for the AI Health Chatbot."""
    print("🤖 AI Health Chatbot (type 'quit' to exit)")
    print("Hi! What are your symptoms?")
    top_results_memory = []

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
