from pydantic import BaseModel, Field


class DependencyCreate(BaseModel):
    depends_on_task_id: int = Field(gt=0)


class DependencyResponse(BaseModel):
    id: int
    task_id: int
    depends_on_task_id: int