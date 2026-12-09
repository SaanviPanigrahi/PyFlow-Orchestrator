import pytest

from app.engine.control import (
    WorkflowControl,
    WorkflowCancelled,
)


def test_initial_status_is_running():
    control = WorkflowControl()

    assert control.get_status() == "RUNNING"


def test_pause_workflow():
    control = WorkflowControl()

    result = control.pause()

    assert result is True
    assert control.get_status() == "PAUSED"


def test_resume_workflow():
    control = WorkflowControl()

    control.pause()
    result = control.resume()

    assert result is True
    assert control.get_status() == "RUNNING"


def test_cancel_workflow():
    control = WorkflowControl()

    result = control.cancel()

    assert result is True
    assert control.get_status() == "CANCELLED"


def test_cancelled_workflow_raises_exception():
    control = WorkflowControl()

    control.cancel()

    with pytest.raises(WorkflowCancelled):
        control.checkpoint()


def test_cancelled_workflow_cannot_resume():
    control = WorkflowControl()

    control.cancel()

    result = control.resume()

    assert result is False
    assert control.get_status() == "CANCELLED"