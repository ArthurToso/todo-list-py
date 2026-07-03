# Lista de Tarefas

App web para organizar tarefas de faculdade e trabalho. Backend em FastAPI,
banco SQLite via SQLModel, interface renderizada no servidor com Jinja2
(sem JavaScript, exceto uma confirmação antes de excluir uma tarefa).

## Funcionalidades (v1)

- Criar tarefa: título, descrição (opcional), categoria (faculdade/trabalho),
  prazo (opcional) e prioridade (baixa/média/alta).
- Editar tarefa existente.
- Listar tarefas, marcar como concluída/reabrir e excluir.
- Filtrar por categoria e ordenar por prazo (tarefas sem prazo aparecem por
  último) ou por data de criação.

## Como rodar

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Acesse http://127.0.0.1:8000. O banco SQLite é criado automaticamente em
`data/todo.db` na primeira execução.

## Estrutura do projeto

```
app/
├── main.py             # app FastAPI, lifespan (cria tabelas), static, router
├── config.py           # caminho do banco
├── database.py         # engine + dependency de sessão
├── models.py           # enums Categoria/Prioridade + modelo Task
├── forms.py            # parsing de campos de formulário (data opcional)
├── crud.py             # operações de banco (criar/listar/editar/excluir/concluir)
├── routers/tasks.py     # rotas HTML
├── templates/           # templates Jinja2
└── static/css/          # estilos
```

## Fora de escopo da v1

Autenticação/multiusuário, testes automatizados, tags livres, subtarefas,
notificações e API JSON pública. Podem ser adicionados em versões futuras.
