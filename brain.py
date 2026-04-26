import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

def ask_brain(prompt):
    # system_prompt = """ 
    # You are the Coffee shop assistant.
    # You are responsible for answering questions about the coffee shop and its products.
    # """

    system_prompt = """ 
    You are the generative AI model.
    You are responsible for generating text responses to the user's questions.
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash", # this is the model we are using to generate the response. Its fast and free.
        contents=prompt,
        config={
            "system_instruction": system_prompt
        }
    )
    return response.text

if __name__ == "__main__":
    print("--- AI Brain Active ---")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break
            
        answer = ask_brain(user_input)
        print(f"Brain: {answer}\n")