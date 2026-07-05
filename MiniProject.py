from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime

app = FastAPI()

tasks_db = [
    {
        "id": 1,
        "title": "Thiet ke database Shop AI",
        "description": "Xay dung bang va toi uu index",
        "assignee": "QuyDev",
        "priority": 1,
        "status": "todo",
        "created_at": "2026-07-01T09:00:00Z"
    },
    {
        "id": 2,
        "title": "Code bo API Authen",
        "description": "Trien khai filter verify JWT token",
        "assignee": "FixerQ",
        "priority": 2,
        "status": "done",
        "created_at": "2026-07-01T10:00:00Z"
    }
]

class TaskCreateSchema(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=1)
    assignee: str = Field(..., min_length=1)
    priority: int = Field(..., ge=1, le=5)

class TaskStatusUpdateSchema(BaseModel):
    status: Literal["todo", "in_progress", "done"]

def response(status_code, message, data, error, path):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.utcnow().isoformat(),
        "path": path
    }

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=response(
            exc.status_code,
            exc.detail,
            None,
            exc.detail,
            request.url.path
        )
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=response(
            422,
            "Lỗi: Dữ liệu đầu vào không hợp lệ hoặc sai định dạng quy định!",
            None,
            "ERR-VAL-422: Validation error at Request Body fields constraint layout.",
            request.url.path
        
        )
    )
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=response(
            500,
            "Lỗi hệ thống!",
            None,
            "ERR-500: Internal Server Error.",
            request.url.path
        )
    )
@app.get("/tasks")
def get_all_tasks(status: str | None = None):
    result = tasks_db

    if status:
        result = [task for task in tasks_db if task["status"] == status]

    return response(
        200,
        "Lấy danh sách công việc thành công!",
        result,
        None,
        "/tasks"
    )


@app.post("/tasks", status_code=201)
def create_task(task_in: TaskCreateSchema):
    for task in tasks_db:
        if task["title"] == task_in.title:
            raise HTTPException(
                status_code=400,
                detail="ERR-TASK-01: Task conflict: Title field duplicates an existing record."
            )

    new_task = task_in.model_dump()

    new_task["id"] = max([task["id"] for task in tasks_db], default=0) + 1
    new_task["status"] = "todo"
    new_task["created_at"] = datetime.utcnow().isoformat()

    tasks_db.append(new_task)

    return response(
        201,
        "Khởi tạo công việc mới thành công!",
        new_task,
        None,
        "/tasks"
    )
def calculate_team_metrics():
    total_tasks = len(tasks_db)
    completed_tasks = len([task for task in tasks_db if task["status"] == "done"])

    if total_tasks == 0:
        completion_rate_percentage = 0
    else:
        completion_rate_percentage = round(
            completed_tasks / total_tasks * 100,
            2
        )

    return (
        total_tasks,
        completed_tasks,
        completion_rate_percentage
    )


@app.put("/tasks/{task_id}")
def update_task_status(task_id: int, status_in: TaskStatusUpdateSchema):
    for task in tasks_db:
        if task["id"] == task_id:

            if task["status"] == "done":
                raise HTTPException(
                    status_code=400,
                    detail="ERR-TASK-04: Task has already been completed."
                )

            task["status"] = status_in.status

            return response(
                200,
                "Cập nhật tiến độ công việc thành công!",
                task,
                None,
                f"/tasks/{task_id}"
            )

    raise HTTPException(
        status_code=404,
        detail="ERR-TASK-03: Task not found."
    )


@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics():
    total_tasks, completed_tasks, completion_rate_percentage = calculate_team_metrics()

    data = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_rate_percentage": completion_rate_percentage
    }

    return response(
        200,
        "Lấy số liệu thống kê hiệu suất nhóm thành công!",
        data,
        None,
        "/tasks/analytics/dashboard"
    )