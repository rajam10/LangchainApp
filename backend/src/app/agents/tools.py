from langchain.tools import tool

@tool
def calculator(expression: str) -> str:
    """Calculate a mathematical expression."""

    # Use a safe math expression parser in production.
    from simpleeval import simple_eval

    return str(simple_eval(expression))


@tool
def search_knowledge_base(question: str) -> str:
    """Search information in uploaded documents."""

    from app.rag.retriever import retrieve_documents

    docs = retrieve_documents(question)

    return "\n".join(
        doc.page_content for doc in docs
    )


@tool
def create_task(title: str, description: str) -> dict:
    """Create a task in the task management system."""

    # Replace this with an actual database operation.
    return {
        "status": "created",
        "title": title,
        "description": description
    }