from datetime import date, datetime
from enum import Enum

from sqlmodel import Field, SQLModel


class Categoria(str, Enum):
    FACULDADE = "faculdade"
    TRABALHO = "trabalho"


class Prioridade(str, Enum):
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"


class Task(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    titulo: str = Field(min_length=1)
    descricao: str | None = None
    categoria: Categoria
    prazo: date | None = None
    prioridade: Prioridade
    concluida: bool = False
    criada_em: datetime = Field(default_factory=datetime.utcnow)
