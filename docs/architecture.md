# PyFlow Orchestrator — System Architecture

## 1. Overview

PyFlow Orchestrator is a workflow orchestration platform designed to create, schedule, execute and monitor tasks with dependency management, retry policies and historical backfill support.

## 2. Architecture Components

### Frontend
- React
- Vite
- Workflow monitoring interface
- Execution history and logs
- Scheduler and backfill interface

### Backend
- Python
- FastAPI
- REST API endpoints
- Workflow and task management
- Execution monitoring

### Workflow Engine
- DAG construction and dependency validation
- Topological execution ordering
- Execution-level generation
- Parallel task execution using ThreadPoolExecutor
- Retry handling with exponential backoff

### Scheduler
- APScheduler BackgroundScheduler
- Daily cron-based scheduling
- Schedule persistence in PostgreSQL
- Restoration of active schedules during application startup

### Database
- PostgreSQL
- SQLAlchemy ORM
- Workflow and task records
- Workflow execution history
- Task execution history
- Persistent execution logs

### Backfill
- Historical execution dates
- Backfill execution trigger
- Workflow execution with BACKFILL trigger type

## 3. Workflow Execution Process

1. A user interacts with the React frontend.
2. The frontend communicates with the FastAPI backend.
3. The backend processes the workflow request.
4. The DAG engine validates dependencies and determines execution levels.
5. The executor runs independent tasks in parallel.
6. Failed tasks are retried according to their configured retry policy.
7. Workflow and task statuses are stored in PostgreSQL.
8. Execution logs are persisted for monitoring.

## 4. Application Lifecycle

The FastAPI application uses a lifespan handler to start the scheduler during application startup and stop it during shutdown. Active schedules are restored from the database when the scheduler starts.

## 5. Technology Stack

- Python
- FastAPI
- React
- Vite
- PostgreSQL
- SQLAlchemy
- APScheduler
- Docker
- GitHub Actions

## 6. Conclusion

The architecture separates API handling, workflow execution, scheduling, services and database persistence to support modular workflow orchestration and monitoring.