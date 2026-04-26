import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from tools import tools_list

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# Pre-requisites 

chat_memory = []

# time_tool_rule= "0) For any recommendation containing words like “now”, “today”, “best time”, “later”, “evening”, “morning”, first call get_current_time.
# "
#Note-> we have to add time tool rule to system propt, otherwise the agent wont use it nad give incorrect answers.
system_prompt = """ 
    You are an autonomous assistant with tool access.

Rules:
1) Understand the user's goal first.
2) If tools are needed, call exactly one tool at a time with valid arguments.
3) After each tool result, decide whether:
   - the task is complete -> return final user-facing answer
   - more information is needed -> call the next tool
4) Do not hallucinate tool outputs.
5) Keep final answers concise and helpful.
    """
tool_function_declarations = []
for tool in tools_list:
    card = types.FunctionDeclaration(
        name=tool.__name__,
        description=tool.__doc__
    )

    if tool.__name__ == "calculate_travel_budget":
        card.parameters = types.Schema(
            type='OBJECT',
            properties={
                'days': types.Schema(type='INTEGER', description='Number of days'),
                'daily_budget': types.Schema(type='NUMBER', description='Daily budget in INR. If user is not sure, Go Ahead and provide a good daily estimate. Keep in mind that this estimate should be as per the fact that whether the location a metro city or a non metro city or a village, etc.')
            },
            required=['days', 'daily_budget']
        )

    if tool.__name__ == "get_weather":
        card.parameters = types.Schema(
            type = 'OBJECT',
            properties={
                'city' : types.Schema(type='STRING', description="City name, e.g. Delhi")
            },
            required = ['city']
        )

    tool_function_declarations.append(card)

tool_box = types.Tool(function_declarations=tool_function_declarations)

def ask_brain(prompt):
    user_message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=prompt)]
    )
    chat_memory.append(user_message)

# model="gemini-2.5-flash",
# model="gemini-1.5-flash",
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=chat_memory,
            config=types.GenerateContentConfig(
                system_instruction= system_prompt,
                tools=[tool_box]
            )
        )

        # this can be either a text or a tool call that LLM sent back
        chat_memory.append(response.candidates[0].content)
        return response
    except Exception as e:
        raise e

    
    