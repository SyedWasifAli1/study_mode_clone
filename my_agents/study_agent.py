# agents/study_agent.py
import os
from agents import Agent, OpenAIChatCompletionsModel, AsyncOpenAI, set_tracing_disabled

# Turn off tracing (optional)
set_tracing_disabled(disabled=True)

# read key from env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# If you want to route Agents SDK calls to Gemini via the OpenAI-compatible endpoint:
# this base_url is the OpenAI-compatible wrapper path Google exposes.
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

# Create an AsyncOpenAI client that points to the Gemini openai-compatible endpoint
external_client = AsyncOpenAI(api_key=GEMINI_API_KEY, base_url=BASE_URL)

# Choose the Gemini model name supported by that endpoint
llm_model = OpenAIChatCompletionsModel(model="gemini-2.5-flash", openai_client=external_client)

# Instructions: agent should be strict about JSON output for quiz/review flows
INSTRUCTIONS = """
You are StudyAgent — a friendly educational tutor. Behavior rules:
- If the user asks for an explanation, return a short, numbered explanation in plain text.
- If the user asks for a QUIZ, return ONLY a JSON object exactly like:
  {"question":"...","options":["optA","optB","optC","optD"],"answer":"optB"}
- If the user asks for a REVIEW, return ONLY a JSON array of flashcards:
  [{"front":"Q1","back":"A1"}, {"front":"Q2","back":"A2"}, ...]
- Do not add extra commentary before or after the JSON.
- Keep answers concise and student-friendly.
"""

study_agent = Agent(
    name="StudyAgent",
    instructions=INSTRUCTIONS,
    model=llm_model,
)
