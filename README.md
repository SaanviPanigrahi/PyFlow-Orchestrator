# PyFlow Orchestrator

A workflow orchestration platform designed to create, schedule, execute, and monitor tasks with dependency management, retry policies, and backfill support.

## Features

- **DAG-based workflows:** Define tasks and their dependencies.
- **Task scheduling:** Schedule workflow execution.
- **Retry policies:** Retry failed tasks according to configured policies.
- **Backfills:** Re-run workflows for previous execution periods.
- **Run monitoring:** Track workflow and task execution status.
- **REST API:** Manage workflows and tasks through FastAPI.
- **Interactive API documentation:** Explore endpoints using Swagger UI.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| API Documentation | Swagger / OpenAPI |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |

## Project Structure

```text
PyFlow-Orchestrator/
|-- app/
|   |-- api/
|   |-- engine/
|   |-- models/
|   |-- scheduler/
|   |-- schemas/
|   |-- services/
|-- frontend/
|-- tests/
|-- .github/
|   |-- workflows/
|-- Dockerfile
|-- docker-compose.yml
|-- requirements.txt
|-- README.md
```