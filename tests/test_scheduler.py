from app.scheduler.scheduler import (
    scheduler,
    start_scheduler,
    stop_scheduler,
)


def test_scheduler_start_and_stop():

    # Start the scheduler
    start_scheduler()

    assert scheduler.running is True

    # Stop the scheduler
    stop_scheduler()

    assert scheduler.running is False