# AI SME App — Chatbot AI hỗ trợ kinh doanh cho SME

Ứng dụng AI giúp chủ doanh nghiệp nhỏ (SME) trò chuyện với chatbot AI để được tư vấn kinh doanh: giá cả, marketing, vận hành, khách hàng…

## Kiến trúc

```
┌──────────────────┐        POST /api/chat        ┌───────────────────────────┐
│  Mobile app      │ ──────────────────────────►  │  Backend (FastAPI)        │
│  Flutter         │ ◄──────────────────────────  │  Python 3.11              │
│  iOS + Android   │        JSON response         │                           │
└──────────────────┘                              │  ┌─────────────────────┐  │
                                                  │  │ AI Engine           │  │
                                                  │  │ 1. GPT-4o (OpenAI)  │  │
                                                  │  │ 2. Claude (fallback)│  │
                                                  │  └─────────────────────┘  │
                                                  │  ┌─────────────────────┐  │
                                                  │  │ SQLite              │  │
                                                  │  │ Conversation/Message │  │
                                                  │  └─────────────────────┘  │
                                                  └───────────────────────────┘
```

- **Backend** — FastAPI, gọi GPT-4o làm chính; nếu lỗi (rate limit / timeout) tự fallback sang Claude (Anthropic). Lưu hội thoại vào SQLite.
- **Mobile** — Flutter (1 codebase iOS + Android), màn hình chat gọi `POST /api/chat`.

## Cấu trúc thư mục

```
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py        # Đọc biến môi trường
│   │   ├── database.py      # SQLite + SQLAlchemy
│   │   ├── models.py        # Conversation, Message
│   │   ├── ai_engine.py     # GPT-4o → fallback Claude
│   │   └── main.py          # FastAPI app, endpoints
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── mobile/
│   ├── lib/
│   │   ├── main.dart
│   │   ├── chat_screen.dart
│   │   └── api_service.dart
│   └── pubspec.yaml
├── docker-compose.yml
└── README.md
```

## Chạy local (không Docker)

### 1. Backend

```bash
cd backend

# Tạo virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Cài dependencies
pip install -r requirements.txt

# Copy và điền API key
cp .env.example .env
# Mở .env, điền OPENAI_API_KEY và ANTHROPIC_API_KEY

# Chạy server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend chạy tại `http://localhost:8000`.  
API docs: `http://localhost:8000/docs` (Swagger UI).

### 2. Mobile (Flutter)

```bash
cd mobile

# Cài dependencies
flutter pub get

# Chạy app (trỏ tới backend local)
flutter run --dart-define=API_BASE=http://localhost:8000
```

> **iOS simulator:** `http://localhost:8000` hoạt động bình thường.  
> **Android emulator:** dùng `http://10.0.2.2:8000` thay vì localhost.  
> **Thiết bị thật:** thay bằng IP LAN của máy chạy backend, ví dụ `http://192.168.1.x:8000`.

## Chạy bằng Docker

```bash
# Copy file env và điền API key
cp backend/.env.example backend/.env
# Sửa backend/.env — điền OPENAI_API_KEY, ANTHROPIC_API_KEY

# Build và chạy
docker compose up --build
```

Backend sẽ chạy tại `http://localhost:8000`.

## Cấp API key

1. Lấy **OpenAI API key** tại https://platform.openai.com/api-keys
2. Lấy **Anthropic API key** tại https://console.anthropic.com/settings/keys
3. Mở file `backend/.env` (copy từ `.env.example`), điền:

```env
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

> **Bảo mật:** Không commit file `.env` lên git. File `.gitignore` đã loại trừ `.env`.

## API

### POST /api/chat

**Request:**
```json
{
  "message": "Làm sao để tăng doanh thu quán cà phê?",
  "conversation_id": "abc-123"
}
```

**Response:**
```json
{
  "reply": "Để tăng doanh thu quán cà phê, bạn có thể...",
  "conversation_id": "abc-123"
}
```

### GET /api/conversations

Trả về danh sách hội thoại đã lưu.

### GET /api/conversations/{id}/messages

Trả về lịch sử tin nhắn của một hội thoại.

## Công nghệ

| Thành phần | Công nghệ |
|---|---|
| Backend | Python 3.11, FastAPI, SQLAlchemy |
| AI chính | OpenAI GPT-4o |
| AI dự phòng | Anthropic Claude 3.5 Sonnet |
| Database | SQLite |
| Mobile | Flutter 3.x (iOS + Android) |
| Container | Docker, Docker Compose |