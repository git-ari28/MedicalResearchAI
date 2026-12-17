import os
from dotenv import load_dotenv
from google import genai
from groq import Groq

# Load environment variables
load_dotenv()


class LLMService:

    def __init__(self):

        self.gemini_client = None
        self.groq_client = None

        # Initialize Gemini
        gemini_key = os.getenv("GEMINI_API_KEY")

        if gemini_key:
            self.gemini_client = genai.Client(
                api_key=gemini_key
            )

        # Initialize Groq
        groq_key = os.getenv("GROQ_API_KEY")

        if groq_key:
            self.groq_client = Groq(
                api_key=groq_key
            )

    def generate_response(self, prompt):

        # Try Gemini first
        if self.gemini_client:

            try:
                print("Using Gemini (Primary Provider)...")

                response = self.gemini_client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

                return {
                    "provider": "Gemini",
                    "response": response.text
                }

            except Exception as error:
                print(f"Gemini failed: {error}")
                print("Switching to Groq...")

        # Try Groq as fallback
        if self.groq_client:

            try:
                print("Using Groq (Fallback Provider)...")

                response = self.groq_client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.3
                )

                return {
                    "provider": "Groq",
                    "response": response.choices[0].message.content
                }

            except Exception as error:
                print(f"Groq failed: {error}")

        # Both providers failed
        raise RuntimeError(
            "Both Gemini and Groq are unavailable. "
            "Please check your API keys, network and usage limits."
        )


# Create one reusable service instance
llm_service = LLMService()
