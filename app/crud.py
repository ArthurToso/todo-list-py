from sqlmodel import Session, select

from app.models import Categoria, Task


def create_task(
    session: Session,
    *,
    titulo: str,
    descricao: str | None,
    categoria: Categoria,
    prazo,
    prioridade,
) -> Task:
    task = Task(
        titulo=titulo,
        descricao=descricao,
        categoria=categoria,
        prazo=prazo,
        prioridade=prioridade,
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def list_tasks(
    session: Session,
    categoria: Categoria | None = None,
    ordenar_por: str = "prazo",
) -> list[Task]:
    statement = select(Task)
    if categoria is not None:
        statement = statement.where(Task.categoria == categoria)

    if ordenar_por == "criacao":
        statement = statement.order_by(Task.criada_em.desc())
    else:
        statement = statement.order_by(Task.prazo.is_(None), Task.prazo, Task.criada_em)

    return list(session.exec(statement))


def get_task(session: Session, task_id: int) -> Task | None:
    return session.get(Task, task_id)


def update_task(
    session: Session,
    task: Task,
    *,
    titulo: str,
    descricao: str | None,
    categoria: Categoria,
    prazo,
    prioridade,
) -> Task:
    task.titulo = titulo
    task.descricao = descricao
    task.categoria = categoria
    task.prazo = prazo
    task.prioridade = prioridade
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def delete_task(session: Session, task: Task) -> None:
    session.delete(task)
    session.commit()


def toggle_concluida(session: Session, task: Task) -> Task:
    task.concluida = not task.concluida
    session.add(task)
    session.commit()
    session.refresh(task)
    return task
