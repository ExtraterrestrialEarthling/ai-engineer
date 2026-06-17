from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import AsyncOpenAI
import json

from src.core.config import settings
from src.core.openai_client import get_openai_client
from src.assistant.models import ChatRequest, ChatResponse, ChatMessage
from src.assistant.prompts import SYSTEM_PROMPT
from src.assistant.tools import OPENAI_TOOLS, TOOL_MAP

app = FastAPI(
    title="Banking AI Assistant API",
    description="Умный чат-бот для поддержки клиентов с функцией вызова инструментов (Tool Calling).",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "service": "ai_assistant"}

@app.post("/chat", response_model=ChatResponse, tags=["Assistant"])
async def chat_with_assistant(
    request: ChatRequest, 
    client: AsyncOpenAI = Depends(get_openai_client)
):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    for msg in request.history:
        messages.append({"role": msg.role, "content": msg.content})
        
    messages.append({"role": "user", "content": request.message})
    
    try:
        response = await client.chat.completions.create(
            model=settings.model_name,
            messages=messages,
            tools=OPENAI_TOOLS,
            tool_choice="auto",
            temperature=0.2
        )
        
        response_message = response.choices[0].message
        
        if response_message.tool_calls:
            messages.append(response_message)
            
            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                function_to_call = TOOL_MAP.get(function_name)
                
                if function_to_call:
                    function_args = json.loads(tool_call.function.arguments)
                    function_response = function_to_call(**function_args)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": json.dumps(function_response, ensure_ascii=False),
                    })
                
            second_response = await client.chat.completions.create(
                model=settings.model_name,
                messages=messages,
                temperature=0.2
            )
            final_content = second_response.choices[0].message.content
        else:
            final_content = response_message.content

        new_history = request.history + [
            ChatMessage(role="user", content=request.message),
            ChatMessage(role="assistant", content=final_content)
        ]
        
        return ChatResponse(message=final_content, history=new_history)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OpenAI API Error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.main:app", host=settings.api_host, port=settings.api_port, reload=True)
