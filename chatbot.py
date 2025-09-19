
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

# --- Configuration ---

# Get the Gemini API key from the environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Configure the generative AI client
genai.configure(api_key=GEMINI_API_KEY)

# --- Chatbot State ---

# In-memory store for the chatbot's mode and conversation history.
# In a production app, you would use a database for this.
class ChatbotState:
    def __init__(self):
        self.mode = "Explain"
        self.conversation_history = []

    def set_mode(self, new_mode):
        self.mode = new_mode
        return f"Mode set to {self.mode}"

    def add_to_history(self, role, text):
        self.conversation_history.append({"role": role, "parts": [text]})

    def get_history(self):
        return self.conversation_history

# --- Assistant Logic ---

class Assistant:
    def __init__(self):
        self.state = ChatbotState()
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.transcript = self._load_transcript()

    def _load_transcript(self):
        try:
            with open("transcript.txt", "r") as f:
                return f.read()
        except FileNotFoundError:
            return "Transcript not found."

    def _get_system_prompt(self):
        prompts = {
            "Explain": (
                "You are a helpful study assistant. Your goal is to explain concepts from the video based on the provided transcript. "
                "Use the transcript to provide detailed, clear, and concise explanations. Here is the transcript:\n\n"
            ),
            "Summarize": (
                "You are a helpful study assistant. Your goal is to summarize the key points of the video based on the provided transcript. "
                "Provide a bulleted list of the main topics. Here is the transcript:\n\n"
            ),
            "Recommend": (
                "You are a helpful study assistant. Your goal is to recommend further learning resources based on the concepts in the video. "
                "Suggest articles, books, or other videos. Here is the transcript:\n\n"
            ),
            "Concepts": (
                "You are a helpful study assistant. Your goal is to list the key concepts and terms from the video based on the provided transcript. "
                "Provide a bulleted list of the most important concepts. Here is the transcript:\n\n"
            )
        }
        return prompts.get(self.state.mode, prompts["Explain"]) + self.transcript

    def set_mode(self, mode):
        return self.state.set_mode(mode)

    def handle_question(self, question):
        """Handles a user question by calling the Gemini API."""
        try:
            # Add the user's question to the history
            self.state.add_to_history("user", question)

            # Create a new conversation with the system prompt and history
            chat = self.model.start_chat(history=[
                {"role": "user", "parts": [self._get_system_prompt()]},
                {"role": "model", "parts": ["Understood. I will act as a helpful study assistant."]}
            ] + self.state.get_history())

            # Send the latest question to the model
            response = chat.send_message(question)
            response_text = response.text

            # Add the model's response to the history
            self.state.add_to_history("model", response_text)

            return response_text

        except Exception as e:
            print(f"Error calling Gemini API: {e}")
            return "Sorry, I'm having trouble connecting to the AI model right now."

# --- Singleton Instance ---

assistant = Assistant()
