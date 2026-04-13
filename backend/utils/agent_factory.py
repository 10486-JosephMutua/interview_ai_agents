"""
NexusInterview — Agent Factory
--------------------------------
Re-exports create_agent from langchain.agents (LangChain v1.0+ API).

Correct usage:
    from langchain.agents import create_agent
    from langchain.tools import tool

    @tool
    def score_answer(question: str, answer: str) -> str:
        "Score the candidate answer."
        return "8/10"

    agent = create_agent(
        model=llm,
        tools=[score_answer],
        system_prompt="You are an interviewer."
    )

    # agent is a compiled LangGraph — invoke with messages list
    result = agent.invoke({"messages": [{"role": "user", "content": "evaluate this"}]})
    final_text = result["messages"][-1].content
"""

from langchain.agents import create_agent   # noqa: F401
from langchain.tools import tool            # noqa: F401

from utils.logger import get_logger
logger = get_logger("nexus.agent_factory")
logger.debug("[agent_factory] create_agent imported from langchain.agents")
