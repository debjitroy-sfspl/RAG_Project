
from langchain_core.messages import HumanMessage


class ChatService:

    def __init__(self, chat_graph):
        self.chat_graph = chat_graph

    def ask_question(self, question: str, thread_id: str):

        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        result = self.chat_graph.invoke(
            {
                "question": question,
                "messages": [
                    HumanMessage(content=question)
                ]
            },
            config=config
        )

        return {
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"],
            "thread_id": thread_id
        }
