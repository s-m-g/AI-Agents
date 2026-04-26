from brain_mem_tools import ask_brain, chat_memory
from tools import tools_map
from google.genai import types

def run_agent():
    print("--- Manual Agent System Active ---")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["quit", "exit"]: break
        response = None
        try:
            response = ask_brain(user_input)
        except Exception as e:
            print(f"Exception :>>>>>>>>>>>>>>>")
            print(str(e))
            user_message = types.Content(
                role="user",
                parts=[types.Part.from_text(text = str(e))]
            )
            chat_memory.append(user_message)
            print(f"---------------")
            print(f"Agent: External Layer is facing some issue currently, please try again later !\n")
            print(f"Agent: You can quit current convo by typing quit or exit")
            continue
        
        # Check if the brain wants to use a tool
        # We look at the 'parts' of the response
        for part in response.candidates[0].content.parts:
            
            # CASE A: The brain wants to call a function
            if part.function_call:
                fn_name = part.function_call.name
                args = part.function_call.args # Gemini returns a dict-like object here
                fn_to_call = tools_map[fn_name]

                # 1. Run the actual Python function
                print(f"DEBUG: Brain is requesting tool: {fn_name} and arguments: {args}")
                result = fn_to_call(**args) # This spreads the dictionary into the function
                
                # 2. Format the tool result for the brain
                # The 'name' must match the function call name
                tool_response = types.Content(
                    role="user", # In manual mode, tool results are sent back as 'user' or 'function' role
                    parts=[types.Part.from_function_response(
                        name=fn_name,
                        response={'result': result}
                    )]
                )
                chat_memory.append(tool_response)
                
                # 3. Ask the brain again now that it has the tool result
                print("DEBUG: Feeding tool result back to brain...")
                final_response = ask_brain("The tool returned the result. Please provide the final answer.")
                print(f"Agent: {final_response.text}\n")
            
            # CASE B: The brain just wants to talk
            elif part.text:
                print(f"Agent: {part.text}\n")

        print(f"Agent: You can quit current convo by typing quit or exit")

if __name__ == "__main__":
    run_agent()