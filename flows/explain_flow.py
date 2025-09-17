# flows/explain_flow.py
from agents import Runner
from my_agents.study_agent import study_agent

async def run_explain_flow(topic: str) -> str:
    prompt = f"Explain {topic} to a beginner in 5 numbered steps. Keep it short and friendly."
    result = await Runner.run(starting_agent=study_agent, input=prompt)
    # Agents SDK returns a RunResult with final_output
    return result.final_output
