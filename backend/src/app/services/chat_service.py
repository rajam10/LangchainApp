from app.core.llm import llm
from app.core.prompts import chat_prompt
from app.rag.retriever import retrieve_documents

def ask_question(question: str):

    documents = retrieve_documents(question)

    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    chain = chat_prompt | llm

    response = chain.invoke({
        "context": context,
        "question": question
    })

    return {
        "answer": response.content,
        "sources": [
            doc.metadata for doc in documents
        ]
    }