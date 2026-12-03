from pydantic import BaseModel, Field
from datetime import date

class PatternsAddRequest(BaseModel):
    name: str = Field(min_length=1, max_length=25)
    creation_date: date
    message: str = Field(min_length=1, max_length=10_000)


class PatternsAddResponse(PatternsAddRequest):
    id: int


class PatternsPatchRequest(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=25,)
    creation_date: date | None = Field(None)
    message: str | None = Field(min_length=1, default=None, max_length=10_000)

class PatternAnswer(BaseModel):
    username: str | None = Field(None)
    event_date: date | None = Field(None)
    transaction_sum: int | None = Field(None)

class PatternsFilters(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=25, description='Название шаблона')
    creation_date: date | None = Field(default=None, description='Дата события')
    keywords: str | None = Field(default=None, description='Ключевые слова для поиска')