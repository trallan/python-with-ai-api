from google import genai
import time

client = genai.Client() # Read API k e y
CLIENT_MODEL = "gemini-4-hydrogen"

def FAQ_questions():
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
                "Answer questions using only the rules below. "
                "If the answer isn't there, say you don't know. "
                "Always reply in the same language as the question.\n\n" + rules
            ),
            input=user_input
        )
        print(interaction.output_text)
    except Exception as e:
        print(f"Request failed: {e}")


def get_status():

    def get_case_status(case_id):
        fake_db = {"1001": "Unpaid, due 2027-01-10", "1002": "Paid"}
        return fake_db.get(case_id, "Case not found")

    tools = [{
        "type": "function",
        "name": "get_case_status",
        "description": "Look up the status of a debt case",
        "parameters": {
            "type": "object",
            "properties": {"case_id": {"type": "string"}},
            "required": ["case_id"],
         },
    }]

    print("What case do you want to check status from?")
    print("Type the case, ex. 1001")
    user_input = input()
    start = time.time()

    try:
        interaction = client.interactions.create(
            model=CLIENT_MODEL,
            input=user_input,
            tools=tools,
        )
        print(f"First call: {time.time() - start:.1f} s")

        results = []
        for step in interaction.steps:
            if step.type == "function_call" and step.name == "get_case_status":
                results.append({
                    "type": "function_result",
                    "name": step.name,
                    "call_id": step.id,
                    "result": [{"type": "text", "text": get_case_status(**step.arguments)}],
                })
    except Exception as e:
        print(f"Request failed: {e}")

    if results:
        print(f"Second call: {time.time() - start:.1f} s")
        try:
            interaction = client.interactions.create(
                model=CLIENT_MODEL,
                previous_interaction_id=interaction.id,
                input=results,
                tools=tools,
            )
            print(f"Second call: {time.time() - start:.1f} s")
            print(interaction.output_text)
        except Exception as e:
            print(f"Request failed: {e}")



get_status()
