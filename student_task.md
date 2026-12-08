# Student Task: Create AI Chat Router

## 📋 Task Overview
Create a simple AI chatbot API endpoint using **Google Gemini**

---

## 🎯 Requirements

### 1. Create File: `routers/AIChat.py`

### 2. Implement POST Endpoint: `/ai/chat`

**What it should do:**
- Accept a question from the user
- Send it to Google Gemini AI model
- Return the AI's response

---

## 📦 Schema to Use

```python
# Request Schema
class ChatRequest(BaseModel):
    question: str

# Response Schema
class ChatResponse(BaseModel):
    response: str
```

---

## 🛠️ Technical Specifications

| Component | Value |
|-----------|-------|
| **Router Prefix** | `/ai` |
| **Router Tag** | `["AI Chat"]` |
| **Model** | `ChatGoogleGenerativeAI` |
| **Model Name** | `gemini-2.5-flash-lite` |
| **Temperature** | `0.7` |
| **API Endpoint** | `POST /ai/chat` |
| **Request Body** | `{"question": "your question here"}` |
| **Response Format** | `{"response": "AI answer here"}` |

---

## 📝 Expected Behavior

### Example Request:
```json
POST /ai/chat
{
    "question": "What is FastAPI?"
}
```

### Example Response:
```json
{
    "response": "FastAPI is a modern, fast web framework for building APIs with Python..."
}
```

---
