
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    ToolMessage
)

from app.agents.assistant_agent import agent

AVAILABLE_TOOL_NAMES = {
    "search_knowledge_base",
    "calculator",
    "create_task",
    "list_tasks",
    "request_task_deletion",
    "list_uploaded_documents",
    "request_document_deletion"
}

def extract_text(content):

    if isinstance(content, str):
        return content

    if isinstance(content, list):

        text_parts = []

        for item in content:

            if isinstance(item, dict):

                if item.get("type") == "text":
                    text_parts.append(item.get("text", ""))

            else:

                text_parts.append(str(item))

        return "\n".join(text_parts)

    return str(content)


def run_agent(message: str):

    result = agent.invoke({
        "messages": [
            {"role": "user", "content": message}
        ]
    })

    structured_output = result.get("structured_response")

    if structured_output is None:
        raise RuntimeError(
            "Agent did not return structured output"
        )

    tools_used = list(dict.fromkeys(
        item.name
        for item in result.get("messages", [])
        if (
            isinstance(item, ToolMessage)
            and item.name in AVAILABLE_TOOL_NAMES
        )
    ))

    return {
        "intent": structured_output.intent,
        "requires_tool": structured_output.requires_tool,
        "answer": structured_output.response,
        "tools_used": tools_used
    }

