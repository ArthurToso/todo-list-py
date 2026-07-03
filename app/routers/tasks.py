from datetime import date
from typing import Literal
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlmodel import Session

from app import crud
from app.database import get_session
from app.forms import parse_date_optional
from app.models import Categoria, Prioridade
from app.templating import templates
from app.view import build_task_views, data_cabecalho

router = APIRouter()

Ordenar = Literal["prazo", "criacao", "prioridade"]


def _parse_categoria_filtro(valor: str) -> Categoria | None:
    return Categoria(valor) if valor else None


def _list_url(categoria: Categoria | None, ordenar: str) -> str:
    params = {}
    if categoria is not None:
        params["categoria"] = categoria.value
    if ordenar:
        params["ordenar"] = ordenar
    return f"/?{urlencode(params)}" if params else "/"


@router.get("/")
def read_tasks(
    request: Request,
    categoria: str = "",
    ordenar: Ordenar = "prazo",
    session: Session = Depends(get_session),
):
    categoria_filtro = _parse_categoria_filtro(categoria)
    hoje = date.today()
    tasks = crud.list_tasks(session, categoria=categoria_filtro, ordenar_por=ordenar)
    return templates.TemplateResponse(
        request,
        "tasks/list.html",
        {
            "task_views": build_task_views(tasks, hoje),
            "categoria": categoria_filtro,
            "ordenar": ordenar,
            "categorias": list(Categoria),
            "hoje_label": data_cabecalho(hoje),
        },
    )


@router.get("/tasks/new")
def new_task_form(
    request: Request,
    categoria: str = "",
    ordenar: Ordenar = "prazo",
):
    return templates.TemplateResponse(
        request,
        "tasks/form.html",
        {
            "task": None,
            "categorias": list(Categoria),
            "prioridades": list(Prioridade),
            "action_url": "/tasks",
            "filtro_categoria": categoria,
            "filtro_ordenar": ordenar,
            "titulo_pagina": "Nova tarefa",
            "hoje_label": data_cabecalho(date.today()),
        },
    )


@router.post("/tasks")
def create_task_route(
    titulo: str = Form(...),
    descricao: str = Form(""),
    categoria: Categoria = Form(...),
    prazo: str = Form(""),
    prioridade: Prioridade = Form(...),
    filtro_categoria: str = Form(""),
    filtro_ordenar: str = Form("prazo"),
    session: Session = Depends(get_session),
):
    crud.create_task(
        session,
        titulo=titulo,
        descricao=descricao or None,
        categoria=categoria,
        prazo=parse_date_optional(prazo),
        prioridade=prioridade,
    )
    url = _list_url(_parse_categoria_filtro(filtro_categoria), filtro_ordenar)
    return RedirectResponse(url, status_code=303)


@router.get("/tasks/{task_id}/edit")
def edit_task_form(
    request: Request,
    task_id: int,
    categoria: str = "",
    ordenar: Ordenar = "prazo",
    session: Session = Depends(get_session),
):
    task = crud.get_task(session, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return templates.TemplateResponse(
        request,
        "tasks/form.html",
        {
            "task": task,
            "categorias": list(Categoria),
            "prioridades": list(Prioridade),
            "action_url": f"/tasks/{task_id}",
            "filtro_categoria": categoria,
            "filtro_ordenar": ordenar,
            "titulo_pagina": "Editar tarefa",
            "hoje_label": data_cabecalho(date.today()),
        },
    )


@router.post("/tasks/{task_id}")
def update_task_route(
    task_id: int,
    titulo: str = Form(...),
    descricao: str = Form(""),
    categoria: Categoria = Form(...),
    prazo: str = Form(""),
    prioridade: Prioridade = Form(...),
    filtro_categoria: str = Form(""),
    filtro_ordenar: str = Form("prazo"),
    session: Session = Depends(get_session),
):
    task = crud.get_task(session, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    crud.update_task(
        session,
        task,
        titulo=titulo,
        descricao=descricao or None,
        categoria=categoria,
        prazo=parse_date_optional(prazo),
        prioridade=prioridade,
    )
    url = _list_url(_parse_categoria_filtro(filtro_categoria), filtro_ordenar)
    return RedirectResponse(url, status_code=303)


@router.post("/tasks/{task_id}/delete")
def delete_task_route(
    task_id: int,
    filtro_categoria: str = Form(""),
    filtro_ordenar: str = Form("prazo"),
    session: Session = Depends(get_session),
):
    task = crud.get_task(session, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    crud.delete_task(session, task)
    url = _list_url(_parse_categoria_filtro(filtro_categoria), filtro_ordenar)
    return RedirectResponse(url, status_code=303)


@router.post("/tasks/{task_id}/toggle")
def toggle_task_route(
    task_id: int,
    filtro_categoria: str = Form(""),
    filtro_ordenar: str = Form("prazo"),
    session: Session = Depends(get_session),
):
    task = crud.get_task(session, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    crud.toggle_concluida(session, task)
    url = _list_url(_parse_categoria_filtro(filtro_categoria), filtro_ordenar)
    return RedirectResponse(url, status_code=303)
