from dataclasses import dataclass
from datetime import date

from app.models import Task

MESES_ABREV = [
    "jan", "fev", "mar", "abr", "mai", "jun",
    "jul", "ago", "set", "out", "nov", "dez",
]

MESES_COMPLETOS = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]

DIAS_SEMANA = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


def prazo_info(prazo: date | None, hoje: date) -> tuple[str, str]:
    if prazo is None:
        return "none", "Sem prazo"

    diff = (prazo - hoje).days
    base = f"{prazo.day:02d} {MESES_ABREV[prazo.month - 1]}"

    if diff < 0:
        return "late", f"Atrasada · {base}"
    if diff == 0:
        return "today", "Hoje"
    if diff == 1:
        return "soon", "Amanhã"
    return "normal", base


def data_cabecalho(hoje: date) -> str:
    dia_semana = DIAS_SEMANA[hoje.weekday()]
    mes = MESES_COMPLETOS[hoje.month - 1]
    return f"{dia_semana}, {hoje.day} de {mes}"


@dataclass
class TaskView:
    task: Task
    prazo_tone: str
    prazo_label: str


def build_task_views(tasks: list[Task], hoje: date) -> list[TaskView]:
    views = []
    for task in tasks:
        tone, label = prazo_info(task.prazo, hoje)
        views.append(TaskView(task=task, prazo_tone=tone, prazo_label=label))
    return views
