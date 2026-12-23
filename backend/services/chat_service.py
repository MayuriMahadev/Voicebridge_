from pydantic import BaseModel
from typing import List, Optional
import os
from openai import AsyncOpenAI

class Message(BaseModel):
    role: str
    content: str

class ChatService:
    def __init__(self):
        self._client = None

    @property
    def client(self):
        if not self._client:
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                self._client = AsyncOpenAI(api_key=api_key)
            else:
                print("Warning: OPENAI_API_KEY not found in environment variables.")
        return self._client

    async def get_response(self, messages: List[Message]) -> str:
        api_key = os.getenv("OPENAI_API_KEY")
        
        # Check if API key is missing or is the default placeholder
        if not self.client or not api_key or api_key.strip() == "your_api_key_here":
            print("Using Mock AI Response (Invalid/Missing API Key)")
            return self._get_mock_response(messages)

        try:
            # Convert Pydantic models to list of dicts
            formatted_messages = [{"role": m.role, "content": m.content} for m in messages]
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=formatted_messages
            )
            return response.choices[0].message.content
        except Exception as e:
            # Fallback to mock if real API fails (e.g. Quota exceeded, 401 even if key looked real)
            print(f"OpenAI API Error: {e}. Falling back to Mock.")
            if "Incorrect API key" in str(e) or "401" in str(e):
                 return self._get_mock_response(messages)
            return f"Error communicating with AI: {str(e)}"

    def _get_mock_response(self, messages: List[Message]) -> str:
        last_message = messages[-1].content.lower()
        if "hello" in last_message:
            return "Hello! I am the Bridge AI Assistant. How can I help you today?"
        elif "help" in last_message:
            return "I can assign you with Speech-to-Text and Text-to-Speech features. Just ask!"
        else:
            return f"I am currently in 'Demo Mode' because the OpenAI API Key is missing. I received your message: '{messages[-1].content}'. Please configure the backend/.env file for real AI responses."

chat_service = ChatService()

