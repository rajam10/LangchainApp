# from langchain_google_genai import ChatGoogleGenerativeAI

# from app.core.config import settings


# llm = ChatGoogleGenerativeAI(
#     model=settings.GEMINI_MODEL,
#     google_api_key=settings.GOOGLE_API_KEY,
#     temperature=settings.LLM_TEMPERATURE,
#     max_output_tokens=1024,
#     timeout=120,
# )

from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings


llm = ChatGoogleGenerativeAI(
    model=settings.GEMINI_MODEL,
    api_key=settings.GOOGLE_API_KEY,
    temperature=settings.LLM_TEMPERATURE,
    max_output_tokens=1024,
    timeout=120,
)