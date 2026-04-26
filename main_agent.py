from brain_mem_tools import ask_brain, chat_memory
from tools import tools_map
from google.genai import types

MAX_STEPS = 6

#Note -> Replace existing system prompt with below prompt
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

def run_agent():
    print("--- Agent v2 System Active ---")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ["quit", "exit"]:
            break

        try:
            # Initial request
            response = ask_brain(user_input)
        except Exception:
            print("Agent: Brain call failed at start. Try again.\n")
            continue

        step = 0
        final_text_sent = False

        while step < MAX_STEPS:
            step += 1
            content = response.candidates[0].content
            parts = content.parts if content and content.parts else []

            function_call_part = None
            text_parts = []

            for part in parts:
                if part.function_call:
                    function_call_part = part
                    break
                if part.text:
                    text_parts.append(part.text)

            # If model returned final text and no tool call -> done
            if function_call_part is None:
                if text_parts:
                    print(f"Agent: {' '.join(text_parts)}\n")
                    final_text_sent = True
                break

            # Tool call path
            fn_name = function_call_part.function_call.name
            args = dict(function_call_part.function_call.args or {})

            fn_to_call = tools_map.get(fn_name)
            if not fn_to_call:
                tool_result = f"Tool '{fn_name}' is not available."
            else:
                try:
                    print(f"DEBUG: step={step}, tool={fn_name}, args={args}")
                    tool_result = fn_to_call(**args)
                except Exception as e:
                    tool_result = f"Tool '{fn_name}' failed: {str(e)}"

            # Feed tool result back to model
            tool_response = types.Content(
                role="user",
                parts=[
                    types.Part.from_function_response(
                        name=fn_name,
                        response={"result": tool_result}
                    )
                ]
            )
            chat_memory.append(tool_response)

            # Ask model what to do next (continue loop)
            try:
                response = ask_brain(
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
    run_agent()