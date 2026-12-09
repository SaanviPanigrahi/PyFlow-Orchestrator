
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.database import SessionLocal
from app.models.workflow import ScheduledWorkflow

from app.scheduler.scheduler import (
    scheduler,
    schedule_workflow,
    remove_workflow_schedule,
)


router = APIRouter(
    prefix="/workflows",
    tags=["Scheduling"],
)


class ScheduleRequest(BaseModel):
    hour: int = Field(ge=0, le=23)
    minute: int = Field(ge=0, le=59)


@router.post("/{workflow_id}/schedule/")
def create_schedule(
    workflow_id: int,
    schedule_data: ScheduleRequest,
):
    if not scheduler.running:
        raise HTTPException(
            status_code=503,
            detail="Scheduler is not running",
        )

    try:
        job_id = schedule_workflow(
            workflow_id=workflow_id,
            hour=schedule_data.hour,
            minute=schedule_data.minute,
        )

        job = scheduler.get_job(job_id)

        return {
            "message": "Workflow scheduled successfully",
            "workflow_id": workflow_id,
            "job_id": job_id,
            "scheduled_time": (
                f"{schedule_data.hour:02d}:"
                f"{schedule_data.minute:02d}"
            ),
            "next_run_time": (
                job.next_run_time.isoformat()
                if job and job.next_run_time
                else None
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@router.delete("/{workflow_id}/schedule/")
def remove_schedule(workflow_id: int):
    db = SessionLocal()

    try:
        schedule = (
            db.query(ScheduledWorkflow)
            .filter(
                ScheduledWorkflow.workflow_id == workflow_id,
                ScheduledWorkflow.is_active == True,
            )
            .first()
        )

        if schedule is None:
            raise HTTPException(
                status_code=404,
                detail="Schedule not found",
            )

    finally:
        db.close()

    try:
        remove_workflow_schedule(workflow_id)

        return {
            "message": "Workflow schedule removed successfully",
            "workflow_id": workflow_id,
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@router.get("/{workflow_id}/schedule/")
def get_schedule(workflow_id: int):
    db = SessionLocal()

    try:
        schedule = (
            db.query(ScheduledWorkflow)
            .filter(
                ScheduledWorkflow.workflow_id == workflow_id,
                ScheduledWorkflow.is_active == True,
            )
            .first()
        )

        if schedule is None:
            raise HTTPException(
                status_code=404,
                detail="Schedule not found",
            )

        job_id = f"workflow_{workflow_id}"
        job = scheduler.get_job(job_id)

        return {
            "workflow_id": workflow_id,
            "job_id": job_id,
            "hour": schedule.hour,
            "minute": schedule.minute,
            "is_active": schedule.is_active,
            "next_run_time": (
                job.next_run_time.isoformat()
                if job and job.next_run_time
                else None
            ),
        }

    finally:
        db.close()
