
import logging

from langchain_core.messages import AIMessage

from app.agents.batch_agent import batch_agent

logger = logging.getLogger(__name__)


def run_agent_batch(messages: list[str]) -> list[dict]:
    """
    Execute multiple independent requests using
    LangChain's batch method.
    """

    inputs = [
        {
            "messages": [
                {
                    "role": "user",
                    "content": message
                }
            ]
        }
        for message in messages
    ]

    try:
        results = batch_agent.batch(
            inputs,
            config={
                "max_concurrency": 3
            }
        )

        formatted_results = []

        for message, result in zip(messages, results):

            conversation_messages = result.get(
                "messages", []
            )

            final_message = next(
                (
                    item
                    for item in reversed(conversation_messages)
                    if isinstance(item, AIMessage)
                    and not item.tool_calls
                ),
                None
            )

            if final_message is None:
                answer = "No response was generated."
            else:
                content = final_message.content

                if isinstance(content, str):
                    answer = content
                elif isinstance(content, list):
                    answer = "\n".join(
                        block.get("text", "")
                        for block in content
                        if isinstance(block, dict)
                    )
                else:
                    answer = str(content)

            formatted_results.append({
                "message": message,
                "answer": answer
            })

        return formatted_results

    except Exception:
        logger.exception("Agent batch execution failed")
        raise
