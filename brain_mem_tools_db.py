import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from db_tools import db_tools_list

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

chat_memory_db = []

system_prompt_db = """
You are an autonomous DB assistant with tool access.

Rules:
1) Understand the user's data question first.
2) Use exactly one tool call at a time with valid arguments.
3) For unknown schema details, call list_tables and describe_table first.
4) For run_select_query, generate SQL with named placeholders like %(customer_id)s, %(start_date)s.
5) Do not put real literal values directly in SQL when placeholders are possible.
6) Use run_select_query only for read-only SELECT queries.
5) Do not hallucinate tool output.
6) Keep final answers concise and practical.
"""

tool_function_declarations = []
for tool in db_tools_list:
    card = types.FunctionDeclaration(
        name=tool.__name__,
        description=tool.__doc__
    )

    if tool.__name__ == "list_tables":
        card.parameters = types.Schema(
            type='OBJECT',
            properties={
                'schema': types.Schema(type='STRING', description='MySQL schema/database name')
            },
            required=['schema']
        )

    if tool.__name__ == "describe_table":
        card.parameters = types.Schema(
            type='OBJECT',
            properties={
                'schema': types.Schema(type='STRING', description='MySQL schema/database name'),
                'table': types.Schema(type='STRING', description='MySQL table name')
            },
            required=['schema', 'table']
        )

    if tool.__name__ == "run_select_query":
        card.parameters = types.Schema(
            type='OBJECT',
            properties={
                'sql': types.Schema(type='STRING', description='Read-only SELECT query with placeholders like %(user_id)s'),
                'params': types.Schema(type='OBJECT', description='Optional placeholder dictionary. The local runner may override this.'),
                'max_limit': types.Schema(type='INTEGER', description='Maximum rows to return, between 1 and 500')
            },
            required=['sql']
        )

    tool_function_declarations.append(card)

tool_box_db = types.Tool(function_declarations=tool_function_declarations)


def ask_brain_db(prompt):
    user_message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=prompt)]
    )
    chat_memory_db.append(user_message)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=chat_memory_db,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt_db,
            tools=[tool_box_db]
        )
    )

    chat_memory_db.append(response.candidates[0].content)
    return response
