
from langgraph.checkpoint.sqlite import SqliteSaver

from langgraph.graph import MessagesState, StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.config import settings


class ChatState(MessagesState):
    question: str


llm = ChatGoogleGenerativeAI(
    model=settings.gemini_model,
    google_api_key=settings.google_api_key
)


def chatbot(state: ChatState):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}


builder = StateGraph(ChatState)
builder.add_node("chatbot", chatbot)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)


with SqliteSaver.from_conn_string("conversation_memory.db") as memory:
    memory.setup()

    graph = builder.compile(checkpointer=memory)

    config = {
        "configurable": {
            "thread_id": "debjit_conversation_001"
        }
    }

    response = graph.invoke(
        {
            "messages": [("user", "What is my name?")],
            "question": "What is my name?"
        },
        config=config
    )

    print("\n========== PERSISTED CONVERSATION ==========")

    for message in response["messages"]:
        print(f"{message.type}: {message.content}")
