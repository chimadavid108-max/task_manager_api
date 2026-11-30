from typing import Literal
from fastapi import APIRouter, Query, Depends, Response
from sqlalchemy.orm import Session
import crud
from config import LIST_LIMIT, LIST_OFFSET
from database import get_db
from models import Task, User
from schemas import TaskCreate, TaskOut, TaskUpdate, StatsOut
from routers.authentication import get_current_user

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskOut])
def all_tasks(
    q: str | None = None,
    status: Literal["todo", "in_progress", "done"] | None = None,
    priority: Literal["low", "medium", "high"] | None = None,
    limit: int = Query(LIST_LIMIT, ge=1, le=100),
    offset: int = Query(LIST_OFFSET, ge=0),
    sort_by: Literal["created_at", "due_date", "priority"] = "created_at",
    order: Literal["asc", "desc"] = "desc",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Task]:
    return crud.list_tasks(
        db=db,
        q=q,
        status=status,
        priority=priority,
        offset=offset,
        limit=limit,
        sort_by=sort_by,
        order=order,
        owner_id=user.id,
    )


@router.get("/overdue", response_model=list[TaskOut])
def get_overdue_tasks(
    limit: int = Query(LIST_LIMIT, ge=1, le=100),
    offset: int = Query(LIST_OFFSET, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return crud.overdue_tasks(db=db, limit=limit, offset=offset, owner_id=user.id)


@router.get("/stats", response_model=StatsOut)
def task_statistics(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return crud.tasks_stats(db=db, owner_id=user.id)


@router.get("/{task_id}", response_model=TaskOut)
def find_task(
    task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> Task:
    return crud.get_task(db=db, task_id=task_id, owner_id=user.id)


@router.delete("/{task_id}", status_code=204)
def remove_task(
    task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> Response:
    crud.delete_task(db=db, task_id=task_id, owner_id=user.id)
    return Response(status_code=204)


@router.post("", response_model=TaskOut, status_code=201)
def add_task(
    data: TaskCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Task:
    return crud.create_task(db=db, data=data, owner_id=user.id)


@router.post("/{task_id}/complete", response_model=TaskOut, status_code=200)
def complete(
    task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return crud.complete_task(db=db, task_id=task_id, owner_id=user.id)


@router.post("/{task_id}/reopen", response_model=TaskOut, status_code=200)
def reopen(
    task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return crud.reopen_task(db=db, task_id=task_id, owner_id=user.id)


@router.patch("/{task_id}", response_model=TaskOut)
def edit_task(
    task_id: int,
    data: TaskUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Task:
    return crud.update_task(db=db, task_id=task_id, data=data, owner_id=user.id)
