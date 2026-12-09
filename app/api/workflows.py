
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.workflow import Workflow
from app.schemas.workflow import WorkflowCreate, WorkflowResponse


router = APIRouter(
    prefix="/workflows",
    tags=["Workflows"],
)


@router.post("/", response_model=WorkflowResponse, status_code=201)
def create_workflow(
    workflow_data: WorkflowCreate,
    db: Session = Depends(get_db),
):
    workflow = Workflow(
        name=workflow_data.name,
        description=workflow_data.description,
    )

    db.add(workflow)
    db.commit()
    db.refresh(workflow)

    return workflow


@router.get("/", response_model=list[WorkflowResponse])
def get_workflows(db: Session = Depends(get_db)):
    workflows = (
        db.query(Workflow)
        .order_by(Workflow.id.desc())
        .all()
    )
    return workflows


@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(
    workflow_id: int,
    db: Session = Depends(get_db),
):
    workflow = (
        db.query(Workflow)
        .filter(Workflow.id == workflow_id)
        .first()
    )

    if workflow is None:
        raise HTTPException(
            status_code=404,
            detail="Workflow not found",
        )

    return workflow
