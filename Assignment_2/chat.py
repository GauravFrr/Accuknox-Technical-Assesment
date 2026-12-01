import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")

client = Groq(api_key=GROQ_API_KEY)
MODEL = "openai/gpt-oss-120b"

history = [{"role": "system", "content": "You are a helpful assistant. Keep answers short."}]

while True: 
    user = input("You: ").strip()
    if user.lower() in ("exit", "quit"):
        break
    if not user:
        continue
    history.append({"role": "user", "content": user})
    stream = client.chat.completions.create(model=MODEL, messages=[history[0]] + history[-19:], stream=True)

    print("Bot: ",end = "", flush=True)
    
    reply = ""
    
    for chunk in stream:
        peice = chunk.choices[0].delta.content or ""
        print(peice, end="", flush = True)
        reply += peice
    
    print()

    history.append({"role": "assistant", "content": reply})