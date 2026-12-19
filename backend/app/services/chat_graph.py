
from langgraph.graph import MessagesState

from app.core.config import settings
from app.interfaces.vector_store import VectorStore
from app.interfaces.llm_provider import LLMProvider
from app.repositories.document_repository import DocumentRepository

from langgraph.graph import StateGraph, START, END
from functools import partial


class ChatGraphState(MessagesState):
    question: str
    context: str
    answer: str
    sources: list[dict]


def rag_node(state: ChatGraphState, vector_store: VectorStore,
             llm_provider: LLMProvider, repository: DocumentRepository):

    question = state["question"]

    # 1. Check whether documents are available
    available_documents = repository.list_documents()

    if not available_documents:
        raise ValueError("No documents have been uploaded yet.")

    # 2. Retrieve relevant chunks from ChromaDB
    retrieved_documents = vector_store.search(
        question=question,
        k=settings.retrieval_k
    )

    if not retrieved_documents:
        raise ValueError(
            "No relevant content was found in the uploaded documents."
        )

    # 3. Build context and collect sources
    context_parts = []
    sources = []
    seen_sources = set()

    for doc in retrieved_documents:
        filename = doc.metadata.get("filename", "Unknown")
        page = doc.metadata.get("page", 0)

        context_parts.append(
            f"Source: {filename}, Page: {page}\n"
            f"Content: {doc.page_content}"
        )

        source_key = (filename, page)

        if source_key not in seen_sources:
            sources.append({
                "filename": filename,
                "page": page
            })
            seen_sources.add(source_key)

    context = "\n\n".join(context_parts)

    # 4. Build conversation history (exclude current question)
    previous_messages = state["messages"][:-1]

    history = "\n".join(
        f"{message.type}: {message.content}"
        for message in previous_messages
    )

    # 5. Generate answer using Gemini
    answer = llm_provider.generate_answer(
        question=question,
        context=context,
        history=history
    )

    # 6. Return updated graph state
    return {
        "messages": [
            {"role": "assistant", "content": answer}
        ],
        "context": context,
        "answer": answer,
        "sources": sources
    }

def build_chat_graph(
    vector_store: VectorStore,
    llm_provider: LLMProvider,
    repository: DocumentRepository,
    checkpointer=None
):
    builder = StateGraph(ChatGraphState)

    builder.add_node(
        "rag",
        partial(
            rag_node,
            vector_store=vector_store,
            llm_provider=llm_provider,
            repository=repository
        )
    )

    builder.add_edge(START, "rag")
    builder.add_edge("rag", END)

    return builder.compile(checkpointer=checkpointer)