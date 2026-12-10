# PyFlow Orchestrator – API Documentation

## 1. Overview

PyFlow Orchestrator provides REST APIs using FastAPI. These endpoints manage workflows, tasks, dependencies, workflow execution, monitoring, scheduling, execution history, and historical backfills.

**Base URL:** `http://localhost:8000`

**Interactive API documentation:** `http://localhost:8000/docs`

**API framework:** FastAPI

**Database:** PostgreSQL

## 2. Workflow Management APIs

### Create Workflow
- Method: POST
- Endpoint: `/workflows/`
- Description: Creates a new workflow.
- Response: Workflow details.
- Success status: 201 Created.

### Get All Workflows
- Method: GET
- Endpoint: `/workflows/`
- Description: Retrieves all workflows, ordered by ID descending.

### Get Workflow by ID
- Method: GET
- Endpoint: `/workflows/{workflow_id}`
- Description: Retrieves a specific workflow.
- Error: 404 if the workflow does not exist.

## 3. Task Management APIs

### Create Task
- Method: POST
- Endpoint: `/workflows/{workflow_id}/tasks/`
- Description: Creates a task inside a workflow.
- Success status: 201 Created.
- Errors: 404 if the workflow does not exist; 409 if the task ID already exists in that workflow.

### Get Workflow Tasks
- Method: GET
- Endpoint: `/workflows/{workflow_id}/tasks/`
- Description: Retrieves all tasks belonging to a workflow.
- Error: 404 if the workflow does not exist.

## 4. Task Dependency APIs

### Create Task Dependency
- Method: POST
- Endpoint: `/tasks/{task_id}/dependencies/`
- Description: Adds a prerequisite dependency to a task.
- Success status: 201 Created.
- Validation: Checks task existence, same-workflow membership, duplicate dependencies, self-dependencies, and circular dependencies.

### Get Task Dependencies
- Method: GET
- Endpoint: `/tasks/{task_id}/dependencies/`
- Description: Retrieves the dependencies of a task.
- Error: 404 if the task does not exist.

## 5. Workflow Execution and Control APIs

### Execute Workflow
- Method: POST
- Endpoint: `/workflows/{workflow_id}/execute`
- Description: Loads and validates the workflow DAG, then starts execution in a background thread.
- Response: Execution status and execution order.
- Errors: 404 for an invalid workflow or DAG loading error; 409 if the workflow is already running or paused.

### Pause Workflow
- Method: POST
- Endpoint: `/workflows/{workflow_id}/pause`
- Description: Requests a running workflow to pause.

### Resume Workflow
- Method: POST
- Endpoint: `/workflows/{workflow_id}/resume`
- Description: Resumes a paused workflow.

### Cancel Workflow
- Method: POST
- Endpoint: `/workflows/{workflow_id}/cancel`
- Description: Requests workflow cancellation.

### Get Workflow Control Status
- Method: GET
- Endpoint: `/workflows/{workflow_id}/control-status`
- Description: Retrieves the current in-memory execution-control status.

Note: Active workflow controls and threads are stored in memory.

## 6. Execution History APIs

### Get All Workflow Runs
- Method: GET
- Endpoint: `/workflows/runs/`
- Description: Retrieves execution history across all workflows, including workflow names.

### Get Workflow Runs
- Method: GET
- Endpoint: `/workflows/{workflow_id}/runs/`
- Description: Retrieves execution history for one workflow.

### Get Task Runs
- Method: GET
- Endpoint: `/workflows/{workflow_id}/runs/{run_id}/tasks/`
- Description: Retrieves task execution details for a specific workflow run.

### Get Execution Logs
- Method: GET
- Endpoint: `/workflows/{workflow_id}/runs/{run_id}/logs/`
- Description: Retrieves execution log entries for a specific workflow run.

## 7. Monitoring APIs

### Get Workflow Monitoring
- Method: GET
- Endpoint: `/workflows/{workflow_id}/monitoring/`
- Description: Retrieves workflow execution statistics, success rate, and up to 10 recent runs.

### Get Task Monitoring
- Method: GET
- Endpoint: `/workflows/{workflow_id}/monitoring/tasks/`
- Description: Retrieves task execution statistics and up to 20 recent task runs, including attempts and execution duration.

## 8. Scheduling APIs

### Create Workflow Schedule
- Method: POST
- Endpoint: `/workflows/{workflow_id}/schedule/`
- Request fields:
  - `hour`: Integer from 0 to 23.
  - `minute`: Integer from 0 to 59.
- Description: Schedules a workflow and returns its next run time when available.
- Error: 503 if the scheduler is not running.

### Get Workflow Schedule
- Method: GET
- Endpoint: `/workflows/{workflow_id}/schedule/`
- Description: Retrieves an active workflow schedule and its next run time.
- Error: 404 if no active schedule exists.

### Remove Workflow Schedule
- Method: DELETE
- Endpoint: `/workflows/{workflow_id}/schedule/`
- Description: Removes an active workflow schedule.
- Error: 404 if no active schedule exists.

## 9. Historical Backfill APIs

### Start Backfill
- Method: POST
- Endpoint: `/workflows/{workflow_id}/backfill`
- Request fields:
  - `start_date`: Historical start date.
  - `end_date`: Historical end date.
  - `allow_rerun`: Boolean, default false.
- Description: Executes a workflow for the selected historical date range.
- Errors: 404 if the workflow does not exist; 409 for duplicate backfill execution; 400 for invalid input.

### Get Backfill History
- Method: GET
- Endpoint: `/workflows/{workflow_id}/backfill/history`
- Optional query parameters:
  - `start_date`: Filter from a date.
  - `end_date`: Filter up to a date.
  - `limit`: Maximum results, default 50, minimum 1, maximum 200.
- Description: Retrieves historical backfill executions and their task details.

## 10. API Endpoint Summary

| Module | Number of endpoints |
|---|---:|
| Workflow management | 3 |
| Task management | 2 |
| Task dependencies | 2 |
| Workflow execution and control | 5 |
| Execution history | 4 |
| Monitoring | 2 |
| Scheduling | 3 |
| Historical backfill | 2 |
| **Total** | **23** |

## 11. Testing APIs

The API can be tested using:

1. FastAPI Swagger UI at `http://localhost:8000/docs`.
2. Postman or another REST API client.
3. The PyFlow Orchestrator frontend.

## 12. Conclusion

The PyFlow Orchestrator REST API provides endpoints for workflow creation, task dependency management, DAG execution, execution control, monitoring, scheduling, historical backfills, and execution history. FastAPI connects these operations with the PostgreSQL database and the workflow execution engine.