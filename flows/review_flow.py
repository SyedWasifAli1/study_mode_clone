# flows/review_flow.py
import json, re
from agents import Runner
from my_agents.study_agent import study_agent

async def run_review_flow(topic: str, num_cards: int = 4):
    prompt = (
        f"Create {num_cards} concise flashcards for '{topic}'. "
        "Return ONLY a JSON array like: "
        '[{"front":"Q1","back":"A1"}, {"front":"Q2","back":"A2"}]'
    )

    result = await Runner.run(starting_agent=study_agent, input=prompt)
    text = result.final_output

    try:
        data = json.loads(text)
        if isinstance(data, list):
            return data
    except Exception:
        m = re.search(r'\[.*\]', text, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                pass
    # Fallback: make a single card with full text
    return [{"front": f"Flashcards for: {topic}", "back": text.strip()}]
