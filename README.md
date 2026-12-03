# Simple RAG API

Dự án RAG tối giản dùng LangChain và FastAPI. Hệ thống đọc tài liệu, chia nhỏ nội dung, tìm kiếm bằng TF-IDF và trả lời câu hỏi. Có thể chạy local không cần API key; khi có OpenAI API key, LangChain sẽ dùng LLM để tổng hợp câu trả lời.

## Cấu trúc

```text
.
├── app/
│   ├── main.py              # FastAPI endpoints
│   ├── config.py            # Cấu hình môi trường
│   ├── schemas.py           # Request/response models
│   └── rag/
│       ├── agent.py         # Agent điều phối tìm kiếm và trả lời
│       ├── loader.py        # Nạp/chia tài liệu
│       └── retriever.py     # Tìm kiếm TF-IDF local
├── data/documents/          # Đặt file .txt, .md hoặc .pdf ở đây
├── tests/
├── .env.example
└── requirements.txt
```

## Chạy dự án

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Mở Swagger UI tại `http://127.0.0.1:8000/docs` hoặc gọi API:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"RAG có lợi ích gì?"}'
```

Thêm tài liệu vào `data/documents/`, sau đó khởi động lại API hoặc gọi `POST /reload`.

## Dùng mô hình OpenAI (không bắt buộc)

Điền vào `.env`:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

Nếu không có key, API vẫn chạy và trả về nguyên văn đoạn tài liệu liên quan nhất.

## Kiểm thử

```bash
pytest -q
```
