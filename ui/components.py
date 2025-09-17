import chainlit as cl
from typing import List, Dict
import json

async def show_menu():
    await cl.Message(
        content="📚 Choose a Study Mode (type a topic, then pick a mode):",
    ).send()

# async def show_quiz(parsed_quiz: Dict):
#     """
#     parsed_quiz = {"question":"...", "options":["A","B","C"], "answer":"B"}
#     Each option becomes a button; button payload = {"selected":opt, "correct":answer}
#     """
#     question = parsed_quiz.get("question", "No question returned")
#     options = parsed_quiz.get("options", [])
#     answer = parsed_quiz.get("answer", "")

#     if not options:
#         await cl.Message(content=f"⚠️ Quiz parse failed. Raw:\n```json\n{json.dumps(parsed_quiz, indent=2)}\n```").send()
#         return

#     actions = [
#         cl.Action(
#             name="check_answer",
#             label=opt,
#             payload={"selected": opt, "correct": answer}
#         )
#         for opt in options
#     ]
#     await cl.Message(content=f"🎯 **{question}**", actions=actions).send()

# ui/components.py
import chainlit as cl
from typing import List, Dict
import json

async def show_menu():
    await cl.Message(
        content="📚 Choose a Study Mode (type a topic, then pick a mode):",
    ).send()

async def show_quiz(question: Dict):
    """
    question = {"question": "...", "options": [...], "answer": "correct option"}
    Each option becomes a button with payload {'selected': opt, 'correct': correct}
    """
    q_text = question.get("question", "No question returned")
    options = question.get("options", []) or []
    correct = question.get("answer", "")

    if not options:
        # If options missing, show the raw question and skip buttons
        await cl.Message(content=f"⚠️ Invalid quiz question (no options):\n{json.dumps(question, indent=2)}").send()
        return

    actions = []
    for opt in options:
        actions.append(
            cl.Action(
                name="check_answer",
                label=opt,
                payload={"selected": opt, "correct": correct}
            )
        )

    # Stop Quiz button must include payload (can be empty dict)
    actions.append(
        cl.Action(
            name="stop_quiz",
            label="🛑 Stop Quiz",
            payload={}
        )
    )

    await cl.Message(content=f"❓ {q_text}", actions=actions).send()

async def show_flashcards(cards: List[Dict]):
    """
    cards = [{"front":"Q","back":"A"}, ...]
    Show each card with a 'Show answer' button (payload {'answer': back})
    """
    if not cards:
        await cl.Message(content="⚠️ No flashcards returned.").send()
        return

    for idx, c in enumerate(cards, start=1):
        front = c.get("front", "(no front)")
        back = c.get("back", "(no back)")
        await cl.Message(
            content=f"🃏 **Card {idx}**\n{front}",
            actions=[cl.Action(name="flashcard_flip", label="Show answer", payload={"answer": back})]
        ).send()
