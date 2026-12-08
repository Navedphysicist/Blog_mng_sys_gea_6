from pydantic import BaseModel
from typing import Optional

# Schema for incoming data (Request Body)
class BlogCreate(BaseModel):
    title:str
    content:str
    
class BlogUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None   
    

# Schema for outgoing data (Response Body)
class BlogDisplay(BaseModel):
    id:int
    title:str
    content:str
    
    class Config:
        from_attributes = True
    
    
# ===== AI Chat Schemas =====
# Schema for chat request
class ChatRequest(BaseModel):
    question: str

# Schema for chat response
class ChatResponse(BaseModel):
    response: str