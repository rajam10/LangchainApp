
from langchain.agents import create_agent

from app.core.llm import llm
from app.tools.knowledge_tool import search_knowledge_base
from app.tools.calculator_tool import calculator


BATCH_SYSTEM_PROMPT = """
You are Knowly AI's batch assistant.

You can answer independent questions using:
1. Knowledge base search.
2. Calculator.

Rules:
- Use search_knowledge_base for questions about uploaded documents.
- Use calculator for mathematical calculations.
- Answer general questions directly.
- Do not create, update, or delete tasks.
- Do not create or execute approval requests.
- Answer each request independently.
- Do not assume that different requests belong to the same conversation.
"""

batch_agent = create_agent(
    model=llm,
    tools=[
        search_knowledge_base,
        calculator
    ],
    system_prompt=BATCH_SYSTEM_PROMPT
)
