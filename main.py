# # main.py
# import chainlit as cl
# from ui.components import show_menu, show_quiz, show_flashcards
# from flows.explain_flow import run_explain_flow
# from flows.quiz_flow import run_quiz_flow
# from flows.review_flow import run_review_flow

# current_topic = None

# # -------------------------------
# # Start Chat
# # -------------------------------
# @cl.on_chat_start
# async def start():
#     global current_topic
#     current_topic = None
#     await cl.Message(content="👋 Welcome to Study Mode Clone — type a topic to begin.").send()
#     await show_menu()

# # -------------------------------
# # Handle Message (User types topic)
# # -------------------------------
# @cl.on_message
# async def on_message(message: cl.Message):
#     topic = (message.content or "").strip()
#     if not topic:
#         await cl.Message(content="⚠️ Please type a topic (e.g., Photosynthesis)").send()
#         return

#     global current_topic
#     current_topic = topic

#     actions = [
#         cl.Action(
#             name="explain",
#             label="📝 Explain",
#             payload={"mode": "explain", "topic": topic}
#         ),
#         cl.Action(
#             name="quiz",
#             label="🎯 Quiz",
#             payload={"mode": "quiz", "topic": topic}
#         ),
#         cl.Action(
#             name="review",
#             label="🔁 Review",
#             payload={"mode": "review", "topic": topic}
#         ),
#     ]
#     await cl.Message(content=f"📚 Select a mode for **{topic}**:", actions=actions).send()

# # -------------------------------
# # Explain Mode
# # -------------------------------
# @cl.action_callback("explain")
# async def on_explain(action: cl.Action):
#     topic = action.payload.get("topic", current_topic or "Unknown Topic")
#     await cl.Message(content=f"📌 Explaining **{topic}**...").send()
#     result = await run_explain_flow(topic)
#     await cl.Message(content=result).send()

# # -------------------------------
# # Quiz Mode
# # -------------------------------
# @cl.action_callback("quiz")
# async def on_quiz(action: cl.Action):
#     topic = action.payload.get("topic", current_topic or "Unknown Topic")
#     await cl.Message(content=f"📌 Preparing a quiz on **{topic}**...").send()
#     data = await run_quiz_flow(topic)
#     await show_quiz(data)

# # -------------------------------
# # ✅ Quiz Answer Check
# # -------------------------------
# @cl.action_callback("check_answer")
# async def on_check_answer(action: cl.Action):
#     selected = action.payload.get("option", "")
#     correct = action.payload.get("correct", "")

#     if selected == correct:
#         await cl.Message(content=f"✅ Correct! **{selected}**").send()
#     else:
#         await cl.Message(content=f"❌ Wrong! You chose **{selected}**, but correct answer is **{correct}**").send()

# # -------------------------------
# # Review Mode (Flashcards)
# # -------------------------------
# @cl.action_callback("review")
# async def on_review(action: cl.Action):
#     topic = action.payload.get("topic", current_topic or "Unknown Topic")
#     await cl.Message(content=f"📌 Preparing flashcards for **{topic}**...").send()
#     cards = await run_review_flow(topic)
#     await show_flashcards(cards)

# # -------------------------------
# # Flashcard Flip Handler
# # -------------------------------
# @cl.action_callback("flashcard_flip")
# async def on_flashcard_flip(action: cl.Action):
#     back = action.payload.get("answer", "(no answer)")
#     await cl.Message(content=f"🔁 **Answer:** {back}").send()
# main.py

# main.py






















import chainlit as cl
from ui.components import show_menu, show_quiz, show_flashcards
from flows.explain_flow import run_explain_flow
from flows.quiz_flow import run_quiz_flow
from flows.review_flow import run_review_flow

# -------------------------------
# Chat Start
# -------------------------------
@cl.on_chat_start
async def start():
    await cl.Message(content="👋 Welcome to Study Mode Clone — type a topic to begin.").send()
    await show_menu()

# -------------------------------
# Handle Message (User types topic)
# -------------------------------
@cl.on_message
async def on_message(message: cl.Message):
    topic = (message.content or "").strip()
    if not topic:
        await cl.Message(content="⚠️ Please type a topic (e.g., Photosynthesis)").send()
        return

    actions = [
        cl.Action(name="explain", label="📝 Explain", payload={"mode": "explain", "topic": topic}),
        cl.Action(name="quiz", label="🎯 Quiz", payload={"mode": "quiz", "topic": topic}),
        cl.Action(name="review", label="🔁 Review", payload={"mode": "review", "topic": topic}),
    ]
    await cl.Message(content=f"📚 Select a mode for **{topic}**:", actions=actions).send()

# -------------------------------
# Explain Mode
# -------------------------------
@cl.action_callback("explain")
async def on_explain(action: cl.Action):
    topic = action.payload.get("topic", "")
    await cl.Message(content=f"📌 Explaining **{topic}**...").send()
    result = await run_explain_flow(topic)
    await cl.Message(content=result).send()

# -------------------------------
# Quiz Mode (Start) - generates and queues questions
# -------------------------------
@cl.action_callback("quiz")
async def on_quiz(action: cl.Action):
    topic = action.payload.get("topic", "")
    await cl.Message(content=f"📌 Preparing quiz for **{topic}**...").send()

    # Get list of questions (list of dicts)
    questions = await run_quiz_flow(topic, num_questions=5)
    if not questions:
        await cl.Message(content="⚠️ No quiz questions generated.").send()
        return

    # Deduplicate by question text (preserve order)
    seen = set()
    unique = []
    for q in questions:
        qtxt = (q.get("question") or "").strip()
        if not qtxt:
            continue
        if qtxt not in seen:
            seen.add(qtxt)
            # ensure options exist: if not, create placeholder options (so UI doesn't crash)
            opts = q.get("options") or []
            if not isinstance(opts, list) or len(opts) < 2:
                # fallback: make some dummy options (not ideal — better to regenerate/model prompt)
                opts = [qtxt, "Option B", "Option C", "Option D"]
            unique.append({"question": qtxt, "options": opts, "answer": q.get("answer", opts[0] if opts else "")})

    if not unique:
        await cl.Message(content="⚠️ No valid quiz questions after parsing.").send()
        return

    # Save queues in session
    cl.user_session.set("quiz_topic", topic)
    cl.user_session.set("quiz_questions_all", unique)              # all generated (for review)
    cl.user_session.set("quiz_questions_remaining", unique.copy()) # queue: pop from front
    cl.user_session.set("asked_questions", [])                     # asked (for review/tracking)
    cl.user_session.set("quiz_active", True)

    # send first question
    await send_next_question()

# -------------------------------
# send_next_question - pop from remaining queue and show
# -------------------------------
async def send_next_question():
    if not cl.user_session.get("quiz_active", False):
        return

    remaining = cl.user_session.get("quiz_questions_remaining", []) or []

    if not remaining:
        await cl.Message(content="🎉 Quiz finished! No more questions.").send()
        cl.user_session.set("quiz_active", False)
        return

    # pop first
    next_q = remaining.pop(0)
    # update remaining queue
    cl.user_session.set("quiz_questions_remaining", remaining)

    # store correct answer for this question
    cl.user_session.set("correct_answer", next_q.get("answer", ""))

    # push to asked_questions (store the question dict for review)
    asked = cl.user_session.get("asked_questions", []) or []
    asked.append(next_q)
    cl.user_session.set("asked_questions", asked)

    # show question on UI
    await show_quiz(next_q)

# -------------------------------
# check_answer - present correct/wrong and then move to next Q
# -------------------------------
@cl.action_callback("check_answer")
async def on_check_answer(action: cl.Action):
    selected = action.payload.get("selected")
    correct = action.payload.get("correct") or cl.user_session.get("correct_answer", "")

    # Always show correct answer message (user sees whether they were right or wrong)
    if selected and selected.strip() == correct and correct:
        await cl.Message(content=f"✅ Correct — **{selected}**").send()
    else:
        # If selected is missing or wrong, still display correct answer
        if selected:
            await cl.Message(content=f"❌ Wrong. You chose **{selected}**. Correct: **{correct}**").send()
        else:
            await cl.Message(content=f"ℹ️ Correct answer: **{correct}**").send()

    # proceed to next question (unless stopped)
    if cl.user_session.get("quiz_active", False):
        await send_next_question()

# -------------------------------
# stop_quiz
# -------------------------------
@cl.action_callback("stop_quiz")
async def on_stop_quiz(action: cl.Action):
    cl.user_session.set("quiz_active", False)
    # optionally clear queues: uncomment if you want to reset
    # cl.user_session.set("quiz_questions_remaining", [])
    await cl.Message(content="🛑 Quiz stopped!").send()

# -------------------------------
# Review Mode - use asked questions if available, else generate review
# -------------------------------
@cl.action_callback("review")
async def on_review(action: cl.Action):
    topic = action.payload.get("topic", "")

    asked = cl.user_session.get("asked_questions") or []
    if asked:
        cards = [{"front": q.get("question", "(no question)"), "back": q.get("answer", "(no answer)")} for q in asked]
    else:
        cards = await run_review_flow(topic)

    await cl.Message(content=f"📌 Review cards for **{topic}**").send()
    await show_flashcards(cards)

# -------------------------------
# flashcard flip
# -------------------------------
@cl.action_callback("flashcard_flip")
async def on_flashcard_flip(action: cl.Action):
    back = action.payload.get("answer", "(no answer)")
    await cl.Message(content=f"🔁 **Answer:** {back}").send()
