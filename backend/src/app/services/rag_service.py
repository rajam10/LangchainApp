
from langchain_core.output_parsers import StrOutputParser

from app.core.llm import llm

from app.rag.retriever import retrieve_documents

from app.rag.prompts import rag_prompt


def ask_documents(question: str):

    # Step 1: Retrieve relevant documents
    documents = retrieve_documents(
        question=question,
        k=4
    )

    if not documents:

        return {
            "answer": (
                "I couldn't find relevant information "
                "in your uploaded documents."
            ),
            "sources": []
        }

    # Step 2: Prepare context
    context_parts = []

    sources = []

    for doc in documents:

        filename = doc.metadata.get(
            "source",
            "Unknown document"
        )

        page = doc.metadata.get("page")

        # PyMuPDF page numbers are zero-indexed
        page_label = (
            str(int(page) + 1)
            if page is not None
            else None
        )

        source_label = (
            f"{filename}, page {page_label}"
            if page_label
            else filename
        )

        context_parts.append(
            f"""
            [Source: {source_label}]

            {doc.page_content}
            """
        )

        sources.append({
            "filename": filename,
            "page": int(page) + 1 if page is not None else None,
            "excerpt": doc.page_content[:300]
        })

    context = "\n\n".join(context_parts)

    # Step 3: Create LangChain chain
    chain = rag_prompt | llm | StrOutputParser()

    # Step 4: Generate answer using Gemini
    answer = chain.invoke({

        "context": context,

        "question": question

    })

    # Step 5: Return answer and sources
    return {
        "answer": answer,
        "sources": sources
    }
