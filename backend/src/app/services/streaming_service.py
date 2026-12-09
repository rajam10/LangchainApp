
import logging

from app.agents.streaming_agent import streaming_agent

logger = logging.getLogger(__name__)

async def stream_agent_response(
    message: str,
    conversation_id: str
):
    try:
        config = {
            "configurable": {
                "thread_id": conversation_id
            }
        }

        async for mode, chunk in streaming_agent.astream(
            {
                "messages": [
                    {"role": "user", "content": message}
                ]
            },
            config=config,
            stream_mode=["messages", "updates"]
        ):

            if mode != "messages":
                continue

            token, metadata = chunk

            if metadata.get("langgraph_node") != "model":
                continue

            text = token.text

            if text:
                yield text

    except Exception:
        logger.exception("Agent streaming failed")
        yield "\nSorry, I couldn't complete that request."



# async def stream_agent_response(message: str):
#     try:
#         async for mode, chunk in streaming_agent.astream(
#             {
#                 "messages": [
#                     {"role": "user", "content": message}
#                 ]
#             },
#             stream_mode=["messages", "updates"]
#         ):

#             if mode != "messages":
#                 continue

#             token, metadata = chunk

#             # Only display tokens from the agent's model.
#             # Tool execution output should not appear as chat text.
#             if metadata.get("langgraph_node") != "model":
#                 continue

#             text = token.text

#             if text:
#                 yield text

#     except Exception:
#         logger.exception("Agent streaming failed")
#         yield "\nSorry, I couldn't complete that request."
