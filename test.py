from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

# Lightweight financial chatbot model
MODEL_NAME = "RoamifyMML/financial-advice-gpt2"

print(f"Loading model {MODEL_NAME} …")
chatbot = pipeline(
    "text-generation",
    model=MODEL_NAME,
    tokenizer=MODEL_NAME,
    device=-1  # force CPU
)

print("💬 Financial Advice Chatbot (lightweight GPT-2) — type 'quit' to exit\n")

while True:
    user_input = input("You: ")
    if user_input.lower() in ["quit", "exit"]:
        print("Bot: Goodbye 👋")
        break

    # Prompt style for better results
    prompt = f"User: {user_input}\nFinancial Advisor:"
    
    response = chatbot(
        prompt,
        max_new_tokens=100,
        do_sample=True,
        temperature=0.7,
        top_p=0.9
    )
    
    # Extract bot’s reply
    reply = response[0]["generated_text"].split("Financial Advisor:")[-1].strip()
    print("Bot:", reply)
