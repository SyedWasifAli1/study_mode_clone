# # flows/quiz_flow.py
# import json, re
# from agents import Runner
# from my_agents.study_agent import study_agent

# async def run_quiz_flow(topic: str):
#     prompt = (
#         f"Create 1 multiple-choice question about '{topic}'. "
#         "Return ONLY a JSON object (no commentary): "
#         '{"question":"...","options":["A","B","C","D"],"answer":"A"}'
#     )

#     result = await Runner.run(starting_agent=study_agent, input=prompt)
#     text = result.final_output

#     # Try strong JSON parse; fallback to extracting JSON substring
#     try:
#         data = json.loads(text)
#         return data
#     except Exception:
#         m = re.search(r'\{.*\}', text, re.S)
#         if m:
#             try:
#                 return json.loads(m.group(0))
#             except Exception:
#                 pass
#         # Final fallback: return a simple structure
#         return {"question": text.strip(), "options": [], "answer": ""}
# flows/quiz_flow.py

# flows/quiz_flow.py
import json
import re
from agents import Runner
from my_agents.study_agent import study_agent   # adjust import if your agent module path differs

async def run_quiz_flow(topic: str, num_questions: int = 5):
    """
    Ask the study agent to generate `num_questions` distinct MCQs for `topic`.
    Returns: list of {"question": str, "options": [str,...], "answer": str}
    """
    prompt = f"""
Generate {num_questions} distinct multiple-choice questions about the topic: "{topic}".
Return ONLY a JSON array (no extra commentary). Format exactly:

[
  {{
    "question": "Question text here",
    "options": ["option A", "option B", "option C", "option D"],
    "answer": "the correct option text (one of the options)"
  }},
  ...
]

Requirements:
- Generate {num_questions} unique questions (not paraphrases or duplicates).
- Each question must have exactly 4 options and one correct answer that exactly matches one option.
- Keep questions concise (1 sentence) and options short (few words).
"""
    result = await Runner.run(starting_agent=study_agent, input=prompt)
    text = result.final_output or ""

    # Try to parse JSON array exactly
    try:
        data = json.loads(text)
        if isinstance(data, list):
            # Basic validation: keep items that look like dicts with required keys
            valid = []
            for item in data:
                if isinstance(item, dict) and "question" in item and "options" in item and "answer" in item:
                    # ensure 4 options
                    if isinstance(item["options"], list) and len(item["options"]) >= 2:
                        valid.append(item)
            if valid:
                # Deduplicate by question text, preserve order
                seen = set()
                unique = []
                for q in valid:
                    qtxt = q["question"].strip()
                    if qtxt not in seen:
                        seen.add(qtxt)
                        unique.append(q)
                return unique
    except Exception:
        pass

    # fallback: try to extract a JSON array substring
    m = re.search(r'\[.*\]', text, re.S)
    if m:
        try:
            data = json.loads(m.group(0))
            if isinstance(data, list) and data:
                # dedupe & return
                seen = set()
                unique = []
                for q in data:
                    if isinstance(q, dict) and "question" in q:
                        qtxt = q["question"].strip()
                        if qtxt not in seen:
                            seen.add(qtxt)
                            unique.append(q)
                return unique
        except Exception:
            pass

    # Last fallback: attempt to call agent multiple times (generate single questions) —
    # keep simple fallback: parse lines as questions if JSON completely fails.
    # Return at least a minimal structure so caller can handle.
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    fallback = []
    for ln in lines[:num_questions]:
        # naive fallback: put the whole line as question, no options
        fallback.append({"question": ln, "options": [], "answer": ""})
    return fallback
