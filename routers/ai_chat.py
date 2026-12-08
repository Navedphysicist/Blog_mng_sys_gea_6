from fastapi import APIRouter, HTTPException
from schema import ChatRequest, ChatResponse
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import load_dotenv

import sqlite3

load_dotenv()

router = APIRouter(
    prefix="/ai",
    tags=["AI Chat"]
)

DB_PATH = "blog_app_gea6.db"


def get_checkpointer():
    """Get SQLite checkpointer for persistent conversation memory"""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    checkpointer = SqliteSaver(conn)
    # Setup creates the necessary tables if they don't exist
    checkpointer.setup()
    return checkpointer


# Initialize checkpointer once
checkpointer = get_checkpointer()

# Initialize agent (replaces ConversationChain)


def initialize_agent():
    """
    Initialize the LangChain agent with persistent SQLite memory.
    Uses modern create_agent API with SqliteSaver checkpointer.
    Conversations persist across restarts in blog_app_gea6.db.
    """

    # Initialize ChatOpenAI model
    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite")

    # Create agent with checkpointer for persistent memory
    # This replaces ConversationChain + ConversationBufferMemory
    agent = create_agent(
        model=model,
        tools=[],  # No tools for now, just conversational agent
        checkpointer=checkpointer,  # SQLite persistence
    )

    return agent


# Initialize agent once
agent = initialize_agent()


@router.post("/chat", response_model=ChatResponse)
def chat_with_ai(request: ChatRequest):
    """
    AI Chat endpoint that answers questions about blog posts.
    Uses modern LangChain v1 agent with SqliteSaver for persistence.
    Conversation history is stored in blog_app_gea6.db and persists across restarts.
    """
    try:
        # Validate input
        if not request.question.strip():
            raise HTTPException(
                status_code=400, detail="Question cannot be empty")

        # ==================== APPROACH 1: USING AGENT (WITH MEMORY) ====================
        # This approach uses LangChain agent with SqliteSaver for persistent conversation history
        # The agent automatically manages context and remembers previous messages

        # Configuration with thread_id for conversation persistence
        # thread_id replaces session_id in the old approach
        config = {"configurable": {"thread_id": "default"}}

        # Invoke agent with messages format (new API)
        # Pass only the user's question - agent will maintain conversation history
        result = agent.invoke(
            {"messages": [{"role": "user", "content": request.question}]},
            config
        )

        # Extract response from the last message
        response_content = result["messages"][-1].content

        return ChatResponse(response=response_content)

        # ==================== APPROACH 2: USING ONLY LLM (NO MEMORY) ====================

        # model = ChatGoogleGenerativeAI(
        #     model="gemini-2.5-flash-lite",
        #     temperature=0.7
        # )
        #
        # response = model.invoke(request.question)
        #
        # response_content = response.content
        #
        # return ChatResponse(response=response_content)

        # ==================== APPROACH 3: AGENT WITH BLOG CONTEXT + MEMORY ====================
        # Combines persistent conversation memory with blog context awareness
        # Uses the existing agent (initialized above) with blog data injected via system prompt

        # # Step 1: Get database session (add to function parameters first)
        # # You need to add: from sqlalchemy.orm import Session
        # #                  from fastapi import Depends
        # #                  from db.database import get_db
        # #                  from db.models import DbBlog
        # # Then change function signature to:
        # # def chat_with_ai(request: ChatRequest, db: Session = Depends(get_db)):
        #
        # # Step 2: Fetch all blogs from database
        # blogs = db.query(DbBlog).all()
        #
        # # Step 3: Format blogs into a readable context string
        # blog_context = "\n\n".join([
        #     f"Blog Title: {blog.title}\n"
        #     f"Content: {blog.content}\n"
        #     for blog in blogs
        # ])
        #
        # # Step 4: Create system prompt with blog context
        # system_message = {
        #     "role": "system",
        #     "content": f"""You are a helpful assistant that answers questions about blog posts.
        #
        # Here are the available blogs:
        # {blog_context}
        #
        # Use this information to answer user questions accurately."""
        # }
        #
        # # Step 5: Create user message
        # user_message = {
        #     "role": "user",
        #     "content": request.question
        # }
        #
        # # Step 6: Configuration for conversation persistence
        # config = {"configurable": {"thread_id": "default"}}
        #
        # # Step 7: Invoke AGENT (not model) with both system and user messages
        # # Agent will maintain conversation history via SqliteSaver
        # result = agent.invoke(
        #     {"messages": [system_message, user_message]},
        #     config
        # )
        #
        # # Step 8: Extract response content from agent result
        # response_content = result["messages"][-1].content
        #
        # return ChatResponse(response=response_content)

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error processing request: {str(e)}")


@router.delete("/chat/history")
def clear_chat_history():
    """Clear all chat history from the checkpointer"""
    try:
        # Get a fresh connection to clear the checkpointer tables
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        cursor = conn.cursor()

        # SqliteSaver uses 'checkpoints' and 'writes' tables
        # Clear these tables to delete conversation history
        cursor.execute("DELETE FROM checkpoints WHERE thread_id = 'default'")
        cursor.execute("DELETE FROM writes WHERE thread_id = 'default'")
        conn.commit()
        conn.close()

        return {
            "message": "Chat history cleared successfully",
            "database": "blog_app_gea6.db",
            "thread_id": "default",
            "architecture": "SqliteSaver checkpointer"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error clearing history: {str(e)}")
