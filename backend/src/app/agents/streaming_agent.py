
from langchain.agents import create_agent

from app.core.llm import llm
from app.agents.assistant_agent import tools, SYSTEM_PROMPT


streaming_agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT
)




# from langchain.agents import create_agent
# from langgraph.checkpoint.memory import InMemorySaver

# from app.core.llm import llm
# from app.agents.assistant_agent import tools, SYSTEM_PROMPT

# # Temporary conversation memory
# memory = InMemorySaver()

# streaming_agent = create_agent(
#     model=llm,
#     tools=tools,
#     system_prompt=SYSTEM_PROMPT,
#     checkpointer=memory,
# )
