"""Hand-written implementation of the generated BaseTasksApi.

Subclassing BaseTasksApi registers this class, and the generated routes call it.
Tasks live in memory and are seeded from the simulated fixture file.
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from fastapi import HTTPException

from tasks_api.apis.tasks_api_base import BaseTasksApi
from tasks_api.models.new_task import NewTask
from tasks_api.models.task import Task
from tasks_api.models.task_status import TaskStatus

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "tasks.simulated.json"

_tasks: List[Task] = []


def reset() -> None:
    """Reload the simulated seed data."""
    seed = json.loads(FIXTURE.read_text(encoding="utf-8"))["tasks"]
    _tasks[:] = [Task.model_validate(t) for t in seed]


class TasksApiImpl(BaseTasksApi):
    async def list_tasks(self, status: Optional[TaskStatus]) -> List[Task]:
        return [t for t in _tasks if status is None or t.status == status]

    async def create_task(self, new_task: NewTask) -> Task:
        task = Task(
            id=max((t.id for t in _tasks), default=0) + 1,
            title=new_task.title,
            status=new_task.status or TaskStatus.TODO,
            created_at=datetime.now(timezone.utc),
        )
        _tasks.append(task)
        return task

    async def get_task(self, taskId: int) -> Task:
        for task in _tasks:
            if task.id == taskId:
                return task
        raise HTTPException(status_code=404, detail=f"Task {taskId} not found")


reset()
