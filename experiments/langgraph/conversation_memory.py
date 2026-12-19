from langgraph.graph import MessagesState
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings


class ChatState(MessagesState):
    question: str


llm = ChatGoogleGenerativeAI(
    model=settings.gemini_model,
    google_api_key=settings.google_api_key
)


def chatbot(state: ChatState):
    print("\n--- Chatbot Node Executed ---")

    messages = state["messages"]

    # Send the complete conversation history to Gemini
    response = llm.invoke(messages)

    # Add Gemini's response to the conversation
    return {
        "messages": [response]
    }

# Create graph builder
builder = StateGraph(ChatState)

# Register chatbot node
builder.add_node("chatbot", chatbot)

# Define execution flow
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

with SqliteSaver.from_conn_string("conversation_memory.db") as memory:
    memory.setup()
    graph = builder.compile(checkpointer=memory)

    if __name__ == "__main__":

        config = {
            "configurable": {
                "thread_id": "debjit_conversation_001"
            }
        }

        # First conversation turn
        graph.invoke(
            {
                "messages": [("user", "My name is Debjit.")],
                "question": "My name is Debjit."
            },
            config=config
        )

        print("\n========== SECOND QUESTION ==========")

        # Second conversation turn
        response = graph.invoke(
            {
                "messages": [("user", "What is my name?")],
                "question": "What is my name?"
            },
            config=config
        )

        print("\n========== ORIGINAL CONVERSATION ==========")

        for message in response["messages"]:
            print(f"{message.type}: {message.content}")

        print("\n========== NEW CONVERSATION ==========")

        new_config = {
            "configurable": {
                "thread_id": "another_conversation"
            }
        }

        new_response = graph.invoke(
            {
                "messages": [("user", "What is my name?")],
                "question": "What is my name?"
            },
            config=new_config
        )

        for message in new_response["messages"]:
            print(f"{message.type}: {message.content}")