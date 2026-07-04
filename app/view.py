from dataclasses import dataclass
from datetime import date, timedelta

from app.models import Categoria, Prioridade, Task

MESES_ABREV = [
    "jan", "fev", "mar", "abr", "mai", "jun",
    "jul", "ago", "set", "out", "nov", "dez",
]

MESES_COMPLETOS = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]

DIAS_SEMANA = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
DIAS_SEMANA_ABREV = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]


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


@dataclass
class ResumoStats:
    total: int
    pendentes: int
    atrasadas: int
    concluidas: int
    concluidas_pct: int
    alta_prioridade_aberta: int
    pendentes_por_categoria: dict[str, int]


@dataclass
class CategoriaStat:
    categoria: Categoria
    total: int
    concluidas: int
    pct: int


@dataclass
class DiaResumo:
    dia: str
    data: date
    total: int
    eh_hoje: bool


@dataclass
class ResumoContexto:
    stats: ResumoStats
    hoje_views: list[TaskView]
    semana_views: list[TaskView]
    proximas_views: list[TaskView]
    concluidas_views: list[TaskView]
    categorias_stats: list[CategoriaStat]
    dias_semana: list[DiaResumo]


def build_categorias_stats(tasks: list[Task]) -> list[CategoriaStat]:
    stats = []
    for c in Categoria:
        tasks_categoria = [t for t in tasks if t.categoria == c]
        total = len(tasks_categoria)
        concluidas = sum(1 for t in tasks_categoria if t.concluida)
        stats.append(
            CategoriaStat(
                categoria=c,
                total=total,
                concluidas=concluidas,
                pct=round(concluidas / total * 100) if total else 0,
            )
        )
    return stats


def build_dias_semana(pendentes_com_prazo: list[Task], hoje: date) -> list[DiaResumo]:
    dias = []
    for i in range(7):
        dia_data = hoje + timedelta(days=i)
        total = sum(1 for t in pendentes_com_prazo if t.prazo == dia_data)
        dias.append(
            DiaResumo(
                dia=DIAS_SEMANA_ABREV[dia_data.weekday()],
                data=dia_data,
                total=total,
                eh_hoje=i == 0,
            )
        )
    return dias


def build_resumo_stats(tasks: list[Task], hoje: date) -> ResumoStats:
    total = len(tasks)
    pendentes_tasks = [t for t in tasks if not t.concluida]
    pendentes = len(pendentes_tasks)
    concluidas = total - pendentes
    atrasadas = sum(1 for t in pendentes_tasks if t.prazo is not None and t.prazo < hoje)
    alta_prioridade_aberta = sum(1 for t in pendentes_tasks if t.prioridade == Prioridade.ALTA)
    pendentes_por_categoria = {
        c.value: sum(1 for t in pendentes_tasks if t.categoria == c) for c in Categoria
    }

    return ResumoStats(
        total=total,
        pendentes=pendentes,
        atrasadas=atrasadas,
        concluidas=concluidas,
        concluidas_pct=round(concluidas / total * 100) if total else 0,
        alta_prioridade_aberta=alta_prioridade_aberta,
        pendentes_por_categoria=pendentes_por_categoria,
    )


def build_resumo(tasks: list[Task], hoje: date) -> ResumoContexto:
    stats = build_resumo_stats(tasks, hoje)

    pendentes_com_prazo = [t for t in tasks if not t.concluida and t.prazo is not None]
    hoje_tasks = [t for t in pendentes_com_prazo if t.prazo == hoje]

    fim_semana = hoje + timedelta(days=6)
    semana_tasks = sorted(
        (t for t in pendentes_com_prazo if hoje < t.prazo <= fim_semana),
        key=lambda t: t.prazo,
    )

    concluidas_tasks = sorted(
        (t for t in tasks if t.concluida),
        key=lambda t: t.criada_em,
        reverse=True,
    )[:5]

    return ResumoContexto(
        stats=stats,
        hoje_views=build_task_views(hoje_tasks, hoje),
        semana_views=build_task_views(semana_tasks, hoje),
        proximas_views=build_task_views((hoje_tasks + semana_tasks)[:5], hoje),
        concluidas_views=build_task_views(concluidas_tasks, hoje),
        categorias_stats=build_categorias_stats(tasks),
        dias_semana=build_dias_semana(pendentes_com_prazo, hoje),
    )
