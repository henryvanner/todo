from enum import Enum
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel

app = FastAPI()


class TodoStatus(str, Enum):
    PENDING = "PENDING"
    DONE = "DONE"


class TodoCreate(BaseModel):
    description: str
    status: TodoStatus = TodoStatus.PENDING


class TodoUpdate(BaseModel):
    description: str
    status: TodoStatus


class Todo(BaseModel):
    id: UUID
    description: str
    status: TodoStatus


todos: list[Todo] = []

@app.get("/todos", response_model=list[Todo])
def get_todos() -> list[Todo]:
    return todos


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: UUID) -> Todo:
    for todo in todos:
        if todo.id == todo_id:
            return todo
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="TODO not found")


@app.post("/todos", response_model=Todo, status_code=status.HTTP_201_CREATED)
def create_todo(todo_data: TodoCreate) -> Todo:
    todo = Todo(id=uuid4(), **todo_data.model_dump())
    todos.append(todo)
    return todo


@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: UUID, todo_data: TodoUpdate) -> Todo:
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            updated_todo = Todo(id=todo_id, **todo_data.model_dump())
            todos[index] = updated_todo
            return updated_todo
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="TODO not found")


@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: UUID) -> Response:
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            todos.pop(index)
            return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="TODO not found")
