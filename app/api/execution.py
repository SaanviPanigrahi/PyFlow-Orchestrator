
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from threading import Thread, Lock

from app.database import get_db
from app.services.dag_loader import load_dag_from_database
from app.services.task_registry import TASK_REGISTRY
from app.engine.executor import execute_workflow
from app.engine.control import WorkflowControl, WorkflowCancelled


router = APIRouter(
    prefix="/workflows",
    tags=["Execution"],
)


# In-memory storage for active workflow controls.
workflow_controls = {}
workflow_threads = {}
controls_lock = Lock()


def run_workflow_in_background(dag, control):
    """Execute a workflow in a separate background thread."""

    try:
        execute_workflow(
            dag,
            control=control,
        )

        control.finish("SUCCESS")

    except WorkflowCancelled:
        control.finish("CANCELLED")

    except Exception as error:
        print(f"Background workflow failed: {error}")
        control.finish("FAILED")


@router.post("/{workflow_id}/execute")
def execute_workflow_api(
    workflow_id: int,
    db: Session = Depends(get_db),
):
    try:
        # Load and validate the workflow before starting the thread.
        dag = load_dag_from_database(
            workflow_id=workflow_id,
            db=db,
            task_functions=TASK_REGISTRY,
        )

        with controls_lock:
            existing_control = workflow_controls.get(workflow_id)

            if (
                existing_control is not None
                and existing_control.get_status()
                in ("RUNNING", "PAUSED")
            ):
                raise HTTPException(
                    status_code=409,
                    detail="This workflow is already running or paused.",
                )

            control = WorkflowControl()
            workflow_controls[workflow_id] = control

            thread = Thread(
                target=run_workflow_in_background,
                args=(dag, control),
                daemon=True,
            )

            workflow_threads[workflow_id] = thread
            thread.start()

        return {
            "message": "Workflow execution started",
            "workflow_id": workflow_id,
            "status": "RUNNING",
            "execution_order": dag.get_execution_order(),
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not start workflow: {str(error)}",
        )


@router.post("/{workflow_id}/pause")
def pause_workflow(workflow_id: int):
    with controls_lock:
        control = workflow_controls.get(workflow_id)

    if control is None:
        raise HTTPException(
            status_code=404,
            detail="No workflow execution found.",
        )

    if not control.pause():
        raise HTTPException(
            status_code=409,
            detail=f"Cannot pause workflow in {control.get_status()} state.",
        )

    return {
        "workflow_id": workflow_id,
        "status": control.get_status(),
        "message": "Workflow pause requested.",
    }


@router.post("/{workflow_id}/resume")
def resume_workflow(workflow_id: int):
    with controls_lock:
        control = workflow_controls.get(workflow_id)

    if control is None:
        raise HTTPException(
            status_code=404,
            detail="No workflow execution found.",
        )

    if not control.resume():
        raise HTTPException(
            status_code=409,
            detail=f"Cannot resume workflow in {control.get_status()} state.",
        )

    return {
        "workflow_id": workflow_id,
        "status": control.get_status(),
        "message": "Workflow resumed.",
    }


@router.post("/{workflow_id}/cancel")
def cancel_workflow(workflow_id: int):
    with controls_lock:
        control = workflow_controls.get(workflow_id)

    if control is None:
        raise HTTPException(
            status_code=404,
            detail="No workflow execution found.",
        )

    if not control.cancel():
        raise HTTPException(
            status_code=409,
            detail=f"Cannot cancel workflow in {control.get_status()} state.",
        )

    return {
        "workflow_id": workflow_id,
        "status": control.get_status(),
        "message": "Workflow cancellation requested.",
    }


@router.get("/{workflow_id}/control-status")
def get_workflow_control_status(workflow_id: int):
    with controls_lock:
        control = workflow_controls.get(workflow_id)

    if control is None:
        raise HTTPException(
            status_code=404,
            detail="No workflow execution found.",
        )

    return {
        "workflow_id": workflow_id,
        "status": control.get_status(),
    }
