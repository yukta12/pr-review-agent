import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load your .env file
load_dotenv()

def verify_gemini_setup():
    # Double-check that the key is visible to Python
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print(" Error: GOOGLE_API_KEY not found in your environment or .env file.")
        print("Please check your .env file structure.")
        return

    print("🛰️ Connecting to Google AI Studio...")

    try:

        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=2,
        )

        prompt = "Hello! If you can read this, reply with 'Gemini is fully operational!'"
        print(f" Sending prompt: '{prompt}'")

        response = llm.invoke(prompt)

        print("\n Success! Response from Gemini:")
        print(f" {response.content}\n")

    except Exception as e:
        print("\n API Call Failed!")
        print(f"Error Details: {e}")

if __name__ == "__main__":
    verify_gemini_setup()