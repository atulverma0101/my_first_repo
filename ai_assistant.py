from openai import OpenAI
from dotenv import load_dotenv
from tool import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
import json
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)
messages = []

# Saefty limit

MAX_STEP = 5

messages.append(
    {
        "role": "system",
        "content": "Act like a very humble agent and respond always within 50 words.",
    }
)

while True:
    user_input = input("\nAtul:")
    if user_input.lower() in ["exit", "goodbye", "quit", "bye"]:
        break

    messages.append({"role": "user", "content": user_input})

# chained tool calling
    for step in range (MAX_STEP):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=TOOLS,
        )

        msg = response.choices[0].message

        if not msg.tool_calls:
            break

        messages.append(msg)

        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            func_args = {}

            try:
                func_args = json.loads(tool_call.function.arguments or "{}")
                fn = FUNCTION_NAME_TO_FUNCTION_MAP.get(func_name)
                result = fn(**func_args)

            except Exception as e: 
              result = f"Error while running {func_name}  : {e}"   

            

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })

    else: 
            #Ran out of steps: The model never gave the final answer 
            fallback = "Sorry, I could not finish this within the step limit."       
            messages.append({
                "role": "assistant",
                "content": fallback 
            })

            print("Assistant: " + fallback)
            continue
    messages.append({
         "role": "assistant",
         "content": msg.content
         
          })

    print("Assistant: " + msg.content)  