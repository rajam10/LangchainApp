
import logging

from langchain_core.messages import HumanMessage, AIMessage, AIMessageChunk

from app.agents.streaming_agent import streaming_agent
from app.db.database import SessionLocal
from app.services.conversation_service import (
    add_message,
    get_conversation_messages
)
from app.models.conversation import Conversation

logger = logging.getLogger(__name__)


async def stream_agent_response(
    message: str,
    conversation_id: str
):
    db = SessionLocal()

    try:
        conversation = db.get(
            Conversation,
            conversation_id
        )

        if conversation is None:
            yield "\nConversation not found."
            return

        # Retrieve previous conversation messages.
        previous_messages = get_conversation_messages(
            db,
            conversation_id
        )

        # Convert database messages into LangChain messages.
        chat_history = []

        for item in previous_messages:

            if item.role == "user":
                chat_history.append(
                    HumanMessage(content=item.content)
                )

            elif item.role == "assistant":
                chat_history.append(
                    AIMessage(content=item.content)
                )

        # Save the new user message.
        add_message(
            db=db,
            conversation_id=conversation_id,
            role="user",
            content=message
        )

        # Add the current user message to the agent input.
        agent_messages = chat_history + [
            HumanMessage(content=message)
        ]

        response_parts = []

        async for mode, chunk in streaming_agent.astream(
            {"messages": agent_messages},
            stream_mode=["messages", "updates"]
        ):

            if mode != "messages":
                continue

            token, metadata = chunk

            if metadata.get("langgraph_node") != "model":
                continue

            # if not isinstance(token, AIMessage):
            #     continue

            if not isinstance(token, AIMessageChunk):
                continue

            # Don't expose internal tool-call arguments.
            if token.tool_calls:
                continue

            content = token.text

            if content:
                response_parts.append(content)
                yield content

        # Save the completed assistant response.
        final_answer = "".join(response_parts)

        if final_answer:
            add_message(
                db=db,
                conversation_id=conversation_id,
                role="assistant",
                content=final_answer
            )

    except Exception:
        logger.exception("Persistent agent streaming failed")
        yield "\nSorry, I couldn't complete that request."

    finally:
        db.close()





# import logging

# from app.agents.streaming_agent import streaming_agent

# logger = logging.getLogger(__name__)

# async def stream_agent_response(
#     message: str,
#     conversation_id: str
# ):
#     try:
#         config = {
#             "configurable": {
#                 "thread_id": conversation_id
#             }
#         }

#         async for mode, chunk in streaming_agent.astream(
#             {
#                 "messages": [
#                     {"role": "user", "content": message}
#                 ]
#             },
#             config=config,
#             stream_mode=["messages", "updates"]
#         ):

#             if mode != "messages":
#                 continue

#             token, metadata = chunk

#             if metadata.get("langgraph_node") != "model":
#                 continue

#             text = token.text

#             if text:
#                 yield text

#     except Exception:
#         logger.exception("Agent streaming failed")
#         yield "\nSorry, I couldn't complete that request."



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
