
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy

from app.core.llm import llm

from app.tools.knowledge_tool import (
    search_knowledge_base
)
from app.schemas.agent_output import AgentOutput

from app.tools.calculator_tool import (
    calculator
)

from app.tools.task_tool import (
    create_task,
    list_tasks
)


tools = [
    search_knowledge_base,
    calculator,
    create_task,
    list_tasks
]


SYSTEM_PROMPT = """
You are Knowly AI, an intelligent personal knowledge assistant.

You can use the following tools:

1. search_knowledge_base
   Search the user's uploaded documents.

2. calculator
   Perform mathematical calculations.

3. create_task
   Create a task when the user explicitly requests it.

Instructions:

- Use knowledge search for questions about uploaded documents.
- Use the calculator for mathematical calculations.
- Create tasks only when explicitly requested.
- Never claim a task was created unless the tool confirms success.
- Never invent information from uploaded documents.
- If document search finds no answer, say so clearly.
- Do not invent dates or task details.
- Explain tool results clearly.
- Classify the user's intent accurately.
- Set requires_tool to true if you used a tool.
- Return a clear final response.
"""


agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
    response_format=ToolStrategy(
        schema=AgentOutput
    )
)
















# from langchain.agents import create_agent

# from app.core.llm import llm

# from app.agents.tools import (
#     calculator,
#     search_knowledge_base,
#     create_task
# )

# tools = [
#     calculator,
#     search_knowledge_base,
#     create_task
# ]

# agent = create_agent(
#     model=llm,
#     tools=tools,
#     system_prompt="""
#     You are Knowly AI, a helpful personal assistant.

#     Use the knowledge search tool when the user
#     asks questions about uploaded documents.

#     Use the calculator for mathematical calculations.

#     Use create_task when the user requests a task.

#     Never claim that an action was completed unless
#     the corresponding tool execution succeeds.
#     """
# )

