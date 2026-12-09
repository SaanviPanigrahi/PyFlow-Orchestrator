from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    task_id: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=150)


class TaskResponse(BaseModel):
    id: int
    task_id: str
    name: str
    workflow_id: int

    model_config = ConfigDict(from_attributes=True)