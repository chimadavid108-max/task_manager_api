from datetime import date
from sqlalchemy import func, or_, case
from sqlalchemy.orm import Session
from config import LIST_LIMIT, LIST_OFFSET
from exceptions import EmptyUpdateError, TaskNotFoundError
from models import Task
from schemas import TaskCreate, TaskUpdate

STATUSES = ("todo", "in_progress", "done")
PRIORITIES = ("low", "medium", "high")


def _ordering_query(sort_by, order):
    if sort_by == "priority":
        sort_column = case(
            {"low": 1, "medium": 2, "high": 3}, value=Task.priority, else_=4
        )
    elif sort_by == "due_date":
        sort_column = Task.due_date
    else:
        sort_column = Task.created_at

    if order == "desc":
        primary_sort = sort_column.desc().nulls_last()
    else:
        primary_sort = sort_column.asc().nulls_last()

    return primary_sort


def create_task(db: Session, data: TaskCreate, owner_id: int) -> Task:
    task = Task(owner_id=owner_id, **data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task(db: Session, task_id: int, owner_id: int) -> Task:
    task = db.query(Task).filter_by(id=task_id).filter_by(owner_id=owner_id).first()
    if task is None:
        raise TaskNotFoundError(task_id)
    return task


def list_tasks(
    db: Session,
    owner_id: int,
    q: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    offset: int = LIST_OFFSET,
    limit: int = LIST_LIMIT,
    sort_by: str = "created_at",
    order: str = "desc",
) -> list[Task]:
    pattern = f"%{q}%"
    query = db.query(Task).filter_by(owner_id=owner_id)

    if q is not None:
        query = query.filter(
            or_(Task.title.ilike(pattern), Task.description.ilike(pattern))
        )
    if status is not None:
        query = query.filter(Task.status == status)
    if priority is not None:
        query = query.filter(Task.priority == priority)

    return (
        query.order_by(_ordering_query(sort_by, order), Task.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def update_task(db: Session, task_id: int, data: TaskUpdate, owner_id: int) -> Task:
    task = get_task(db, task_id, owner_id)
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise EmptyUpdateError("No fields to update")
    for field, value in updates.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id, owner_id: int):
    task = get_task(db, task_id, owner_id)
    db.delete(task)
    db.commit()


def complete_task(db: Session, task_id: int, owner_id: int) -> Task:
    task = get_task(db, task_id, owner_id)
    setattr(task, "status", "done")
    db.commit()
    db.refresh(task)
    return task


def reopen_task(db: Session, task_id: int, owner_id: int) -> Task:
    task = get_task(db, task_id, owner_id)
    setattr(task, "status", "todo")
    db.commit()
    db.refresh(task)
    return task


def overdue_tasks(
    db: Session, owner_id: int, limit: int = LIST_LIMIT, offset: int = LIST_OFFSET
) -> list[Task]:
    query = (
        db.query(Task)
        .filter_by(owner_id=owner_id)
        .filter(Task.due_date < date.today())
        .filter(Task.status.is_not("done"))
    )
    return query.order_by(Task.due_date.asc()).offset(offset).limit(limit).all()


def tasks_stats(db: Session, owner_id: int) -> dict[str, int | float | dict[str, int]]:
    total = db.query(func.count(Task.id)).filter_by(owner_id=owner_id).scalar() or 0

    possible_by_status = dict(
        db.query(Task.status, func.count(Task.id))
        .filter_by(owner_id=owner_id)
        .group_by(Task.status)
        .all()
    )

    possible_by_priority = dict(
        db.query(Task.priority, func.count(Task.id))
        .filter_by(owner_id=owner_id)
        .group_by(Task.priority)
        .all()
    )

    overdue = (
        db.query(Task)
        .filter_by(owner_id=owner_id)
        .filter(Task.due_date < date.today())
        .filter(Task.status.is_not("done"))
        .count()
    )

    done = (
        db.query(Task)
        .filter_by(owner_id=owner_id)
        .filter(Task.status == "done")
        .filter(Task.completed_at.is_not(None))
        .count()
    )

    completion_rate = round(done / total, 2) if total else 0.0

    by_status = {s: possible_by_status.get(s, 0) for s in STATUSES}
    by_priority = {p: possible_by_priority.get(p, 0) for p in PRIORITIES}

    return {
        "total": total,
        "by_status": by_status,
        "by_priority": by_priority,
        "overdue": overdue,
        "completion_rate": completion_rate,
    }
