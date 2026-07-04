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
from app.view import build_resumo, build_task_views, data_cabecalho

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


def _sanitize_voltar_para(valor: str, default: str = "/") -> str:
    if valor and valor.startswith("/") and not valor.startswith("//"):
        return valor
    return default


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
            "voltar_para": _list_url(categoria_filtro, ordenar),
            "pagina_ativa": "inicio",
        },
    )


@router.get("/resumo")
def resumo_view(
    request: Request,
    session: Session = Depends(get_session),
):
    hoje = date.today()
    tasks = crud.list_tasks(session, categoria=None, ordenar_por="prazo")
    resumo = build_resumo(tasks, hoje)
    return templates.TemplateResponse(
        request,
        "resumo.html",
        {
            "stats": resumo.stats,
            "hoje_views": resumo.hoje_views,
            "semana_views": resumo.semana_views,
            "proximas_views": resumo.proximas_views,
            "concluidas_views": resumo.concluidas_views,
            "categorias_stats": resumo.categorias_stats,
            "dias_semana": resumo.dias_semana,
            "categorias": list(Categoria),
            "hoje_label": data_cabecalho(hoje),
            "voltar_para": "/resumo",
            "pagina_ativa": "resumo",
        },
    )


@router.get("/tasks/new")
def new_task_form(
    request: Request,
    voltar_para: str = "/",
):
    return templates.TemplateResponse(
        request,
        "tasks/form.html",
        {
            "task": None,
            "categorias": list(Categoria),
            "prioridades": list(Prioridade),
            "action_url": "/tasks",
            "voltar_para": _sanitize_voltar_para(voltar_para),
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
    voltar_para: str = Form("/"),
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
    return RedirectResponse(_sanitize_voltar_para(voltar_para), status_code=303)


@router.get("/tasks/{task_id}/edit")
def edit_task_form(
    request: Request,
    task_id: int,
    voltar_para: str = "/",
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
            "voltar_para": _sanitize_voltar_para(voltar_para),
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
    voltar_para: str = Form("/"),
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
    return RedirectResponse(_sanitize_voltar_para(voltar_para), status_code=303)


@router.post("/tasks/{task_id}/delete")
def delete_task_route(
    task_id: int,
    voltar_para: str = Form("/"),
    session: Session = Depends(get_session),
):
    task = crud.get_task(session, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    crud.delete_task(session, task)
    return RedirectResponse(_sanitize_voltar_para(voltar_para), status_code=303)


@router.post("/tasks/{task_id}/toggle")
def toggle_task_route(
    task_id: int,
    voltar_para: str = Form("/"),
    session: Session = Depends(get_session),
):
    task = crud.get_task(session, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    crud.toggle_concluida(session, task)
    return RedirectResponse(_sanitize_voltar_para(voltar_para), status_code=303)
