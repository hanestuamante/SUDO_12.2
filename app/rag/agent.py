from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import Settings
from app.rag.loader import load_documents
from app.rag.retriever import LocalRetriever


class RAGAgent:
    """Agent điều phối hai bước: tìm ngữ cảnh rồi tạo câu trả lời."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.documents = load_documents(settings.data_dir)
        self.retriever = LocalRetriever(self.documents)
        self.chain = self._build_chain() if settings.openai_api_key else None

    def _build_chain(self):
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Chỉ trả lời từ ngữ cảnh được cung cấp. Nếu ngữ cảnh không đủ, "
                    "hãy nói rõ là không tìm thấy thông tin trong tài liệu.",
                ),
                ("human", "Ngữ cảnh:\n{context}\n\nCâu hỏi: {question}"),
            ]
        )
        model = ChatOpenAI(
            model=self.settings.openai_model,
            api_key=self.settings.openai_api_key,
            temperature=0,
        )
        return prompt | model | StrOutputParser()

    def ask(self, question: str) -> dict:
        matches = self.retriever.search(question, self.settings.top_k)
        sources = [
            {
                "file": document.metadata["source"],
                "chunk": document.metadata["chunk"],
                "score": score,
                "content": document.page_content,
            }
            for document, score in matches
        ]

        if not matches:
            answer = "Không tìm thấy thông tin phù hợp trong tài liệu."
        elif self.chain:
            context = "\n\n".join(document.page_content for document, _ in matches)
            answer = self.chain.invoke({"question": question, "context": context})
        else:
            answer = (
                "Chưa cấu hình OPENAI_API_KEY. Nội dung liên quan nhất trong tài liệu:\n\n"
                + matches[0][0].page_content
            )
        return {"answer": answer, "sources": sources}

