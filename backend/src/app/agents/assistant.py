from langchain.agents import create_agent

from app.core.llm import llm

from app.agents.tools import (
    calculator,
    search_knowledge_base,
    create_task
)

tools = [
    calculator,
    search_knowledge_base,
    create_task
]

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
    You are Knowly AI, a helpful personal assistant.

    Use the knowledge search tool when the user
    asks questions about uploaded documents.

    Use the calculator for mathematical calculations.

    Use create_task when the user requests a task.

    Never claim that an action was completed unless
    the corresponding tool execution succeeds.
    """
)