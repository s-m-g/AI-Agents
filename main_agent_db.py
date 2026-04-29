from brain_mem_tools_db import ask_brain_db, chat_memory_db
from db_tools import db_tools_map
from google.genai import types
import json
import re

#note -> pip install mysql-connector-python

MAX_STEPS = 6


def _collect_local_params(sql):
    placeholders = re.findall(r"%\((\w+)\)s", sql or "")
    unique_placeholders = []
    for name in placeholders:
        if name not in unique_placeholders:
            unique_placeholders.append(name)

    params = {}
    if unique_placeholders:
        print("Agent: Provide values for SQL placeholders.")
    for name in unique_placeholders:
        value = input(f"  - {name}: ")
        params[name] = value
    return params


def run_db_agent():
    print("--- DB Search Agent Active ---")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ["quit", "exit"]:
            break

        try:
            response = ask_brain_db(user_input)
        except Exception:
            print("Agent: Brain call failed at start. Try again.\n")
            continue

        step = 0
        final_text_sent = False

        while step < MAX_STEPS:
            step += 1
            content = response.candidates[0].content
            # parts = content.parts if content and content.parts else []
            parts = []
            if content and content.parts:
                parts = content.parts

            function_call_part = None
            text_parts = []

            for part in parts:
                if part.function_call:
                    function_call_part = part
                    break
                if part.text:
                    text_parts.append(part.text)

            if function_call_part is None:
                if text_parts:
                    print(f"Agent: {' '.join(text_parts)}\n")
                    final_text_sent = True
                break

            fn_name = function_call_part.function_call.name
            args = dict(function_call_part.function_call.args or {})

            fn_to_call = db_tools_map.get(fn_name)
            if not fn_to_call:
                tool_result = f"Tool '{fn_name}' is not available."
                tool_result_for_memory = tool_result
            else:
                try:
                    print(f"DEBUG: step={step}, tool={fn_name}, args={args}")
                    if fn_name == "run_select_query":
                        args["params"] = _collect_local_params(args.get("sql", ""))
                    tool_result = fn_to_call(**args)

                    if fn_name == "run_select_query" and isinstance(tool_result, dict):
                        rows = tool_result.get("rows", [])
                        print(f"Agent: Query executed locally. Rows returned: {len(rows)}")
                        print("Agent: Local row preview (first 5 rows):")
                        print(json.dumps(rows[:5], indent=2, default=str))
                        tool_result_for_memory = {
                            "executed_sql": tool_result.get("executed_sql"),
                            "row_count": tool_result.get("row_count", 0),
                            "note": "Raw rows and parameter values were intentionally not added to model memory.",
                        }
                    else:
                        tool_result_for_memory = tool_result
                except Exception as e:
                    tool_result = f"Tool '{fn_name}' failed: {str(e)}"
                    tool_result_for_memory = tool_result

            tool_response = types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=fn_name,
                        response={"result": tool_result_for_memory}
                    )
                ]
            )
            chat_memory_db.append(tool_response)

            try:
                response = ask_brain_db(
                    "Tool result received. "
                    "If task is complete, provide final answer. "
                    "Else call the next required tool."
                )
            except Exception:
                print("Agent: Brain call failed after tool execution.\n")
                break

        if not final_text_sent:
            print("Agent: I reached the step limit. Please refine your request.\n")


if __name__ == "__main__":
    run_db_agent()
