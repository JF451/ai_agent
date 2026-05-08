from dotenv import load_dotenv
import os
import argparse
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser()
parser.add_argument("user_prompt", type=str)
parser.add_argument("--verbose", action="store_true")
args = parser.parse_args()

# -------------------------
# INITIAL MESSAGE HISTORY
# -------------------------
messages = [
    types.Content(
        role="user",
        parts=[types.Part(text=args.user_prompt)]
    )
]

MAX_ITERATIONS = 20

# -------------------------
# AGENT LOOP
# -------------------------
for _ in range(MAX_ITERATIONS):

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
            temperature=0,
        ),
    )

    # -------------------------
    # Add model output to history
    # -------------------------
    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    content = response.candidates[0].content

    function_responses = []

    # -------------------------
    # TOOL EXECUTION
    # -------------------------
    if content.parts:
        has_tool_call = False

        for part in content.parts:
            if part.function_call:
                has_tool_call = True

                tool_result = call_function(
                    part.function_call,
                    verbose=args.verbose
                )

                if not tool_result.parts:
                    raise Exception("Tool returned no parts")

                function_responses.append(tool_result.parts[0])

                if args.verbose:
                    fr = tool_result.parts[0].function_response
                    if fr:
                        print(f"-> {fr.response}")

        # -------------------------
        # Send tool results back to model
        # -------------------------
        if has_tool_call:
            messages.append(
                types.Content(
                    role="user",
                    parts=function_responses
                )
            )
            continue

    # -------------------------
    # FINAL RESPONSE (NO TOOL CALLS)
    # -------------------------
    if args.verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    print(response.text)
    break

else:
    print("Error: agent did not complete within iteration limit.")
    exit(1)