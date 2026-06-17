from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import AsyncOpenAI

from src.core.config import settings
from src.core.openai_client import get_openai_client
from src.extractor.models import ExtractionRequest, EntityExtractionResponse

app = FastAPI(
    title="Data Extractor API",
    description="Сервис для извлечения именованных сущностей (NER) с использованием Structured Outputs от OpenAI.",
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
    return {"status": "ok", "service": "ner_extractor"}

@app.post("/entities", response_model=EntityExtractionResponse, tags=["Extraction"])
async def extract_entities(
    request: ExtractionRequest, 
    client: AsyncOpenAI = Depends(get_openai_client)
):
    system_prompt = """
    Ты профессиональный аналитик данных. Твоя задача — извлечь все именованные сущности (Адреса, Персоны, События) из предоставленного текста.
    Внимательно проанализируй текст и верни результат строго в запрошенном формате.
    Если каких-то параметров (например, региона или возраста) нет в тексте, передай null/None.
    """
    
    try:
        response = await client.beta.chat.completions.parse(
            model=settings.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.document_text}
            ],
            response_format=EntityExtractionResponse,
            temperature=0.0
        )
        
        extracted_data = response.choices[0].message.parsed
        if not extracted_data:
            raise HTTPException(status_code=500, detail="Модель не смогла сформировать структурированный ответ.")
            
        return extracted_data

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OpenAI API Error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.main:app", host=settings.api_host, port=settings.api_port, reload=True)
