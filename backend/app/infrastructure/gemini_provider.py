
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.core.config import settings
from app.interfaces.llm_provider import LLMProvider


class GeminiProvider(LLMProvider):

    def __init__(self):
        if not settings.google_api_key:
            raise ValueError(
                "GOOGLE_API_KEY is missing from the .env file."
            )

        self.llm = ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.google_api_key
        )

        self.prompt = ChatPromptTemplate.from_template(
            """
            You are a helpful document question-answering assistant.

            Answer using ONLY the information in the provided context.

            Instructions:
            1. Search the supplied context carefully for relevant information.
            2. Information may come from multiple uploaded documents.
            3. Combine relevant information from different documents when necessary.
            4. Mention the source filename and page number when presenting facts.
            5. If the answer is unavailable, clearly state that the
            uploaded documents do not contain enough information.
            6. Never invent facts or references.
            7. Always write your answer in the same language as the Question
            (English, Hindi, or Bengali). The context may be in a different
            language, so translate the facts as needed. Keep filenames,
            numbers, and proper nouns exactly as they appear in the context.
            8. The Conversation History below holds the earlier messages of
            this chat. If the Question is about the conversation itself, such
            as "what was my previous question?", answer from the Conversation
            History, quoting the user's earlier question accurately, for
            example: "Your previous question was: ...". Do not use the
            document context for such questions. Also use the history to
            understand follow-up questions.


            Context:
            {context}

            Question:
            {question}

            Answer:
            """
        )

        self.chain = (
            self.prompt
            | self.llm
            | StrOutputParser()
        )

    def generate_answer(self, question: str, context: str) -> str:
        return self.chain.invoke({
            "question": question,
            "context": context,
        })
