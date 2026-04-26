import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

chat_memory = []
system_prompt = """ 
    You are the generative AI model.
    You are responsible for generating text responses to the user's questions.
    """

def ask_brain(prompt):
    user_message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=prompt)]
    )
    chat_memory.append(user_message)

    response = client.models.generate_content(
        model="gemini-2.5-flash", # this is the model we are using to generate the response. Its fast and free.
        contents=chat_memory,
        config={
            "system_instruction": system_prompt
        }
    )
    ai_response_text = response.text
    ai_message = types.Content(
        role="model", # Gemini uses 'model', not 'assistant'
        parts=[types.Part.from_text(text=ai_response_text)]
    )
    chat_memory.append(ai_message)
    return ai_response_text

if __name__ == "__main__":
    print("--- AI Brain Active ---")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break
            
        answer = ask_brain(user_input)
        print(f"Brain: {answer}\n")