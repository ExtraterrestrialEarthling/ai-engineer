from typing import List, Optional, Union
from pydantic import BaseModel, Field

class Address(BaseModel):
    entity_type: str = Field("address", pattern="^address$")
    country: str
    region: Optional[str] = None
    locality: str
    street: str
    house: str

class PersonFIO(BaseModel):
    first_name: str
    last_name: str
    patronymic: str

class Person(BaseModel):
    entity_type: str = Field("person", pattern="^person$")
    fio: Optional[PersonFIO] = None
    age: Optional[int] = None
    position: str = Field(..., pattern="^(начальник|специалист)$")

class Event(BaseModel):
    entity_type: str = Field("event", pattern="^event$")
    description: str = Field(..., max_length=100)
    date_time: str # ISO 8601

class EntityExtractionResponse(BaseModel):
    entities: List[Union[Address, Person, Event]]

class ExtractionRequest(BaseModel):
    document_text: str
