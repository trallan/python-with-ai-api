from google import genai

client = genai.Client() # Read API k e y
MAX_LEN = 50

with open(".rules.md", encoding="utf-8") as f:
    rules = f.read()

print("Ask me something!")
user_input = input()
if len(user_input) > MAX_LEN:
    print(f"Input is to long, max {MAX_LEN} characters allowed!")
    exit()

try:
    interaction = client.interactions.create(
        model="gemini-3.8-flash",
        system_instruction=(
            "Answer questions using only the company rules below. "
            "If the answer isn't there, say you don't know. "
            "Always reply in the same language as the question.\n\n" + rules
         ),
        input=user_input
    )
    print(interaction.output_text)
except Exception as e:
    print(f"Request failed: {e}")


