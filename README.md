# PyFlow Orchestrator

A Python-based workflow orchestration platform for defining, scheduling, executing and monitoring workflows using Directed Acyclic Graphs (DAGs).

PyFlow Orchestrator helps developers manage automated workflows with task dependencies, parallel execution, retry policies, historical backfills and an interactive monitoring dashboard.

## Project Overview

Traditional script-based automation often relies on separate cron jobs and manual monitoring. This can make it difficult to manage task dependencies, recover from failures and track execution history.

PyFlow Orchestrator provides a centralized platform to define workflows, execute dependent tasks, manage failures and monitor workflow activity.

## Key Features

- **DAG-based Workflow Management:** Define workflows as tasks connected through dependencies.
- **Dependency Resolution:** Use topological sorting to determine task execution order.
- **Parallel Execution:** Execute independent tasks concurrently.
- **Sequential Execution:** Execute dependent tasks after their prerequisites complete.
- **Retry Policies:** Retry failed tasks using exponential backoff.
- **Failure Monitoring:** View recent failed workflow executions and error details.
- **Workflow Controls:** Pause, resume and cancel workflow executions.
- **Task Scheduling:** Schedule workflows for automatic execution.
- **Historical Backfills:** Re-run workflows for selected historical date ranges.
- **Monitoring Dashboard:** View workflow statistics and execution history.
- **Gantt Chart:** Visualize task execution timelines and durations.
- **Execution Logs:** Inspect logs generated during workflow execution.
- **REST API:** Manage workflows and executions using FastAPI.
- **CLI:** Interact with workflows and check execution status from the terminal.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| DAG Execution | Python, ThreadPoolExecutor |
| Scheduling | APScheduler |
| API Documentation | Swagger / OpenAPI |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |

## System Architecture

The application follows a frontend-backend architecture.

1. React Frontend: Provides the workflow management and monitoring interface.
2. FastAPI Backend: Exposes REST API endpoints for workflow operations.
3. DAG Engine: Resolves task dependencies and manages execution order.
4. Execution Engine: Runs independent tasks concurrently and handles retries.
5. Scheduler:Manages scheduled workflow execution.
6. Backfill Service: Supports historical workflow execution.
7. PostgreSQL Database: Stores workflows, tasks, dependencies, execution history and logs.

## Project Structure

```text
PyFlow-Orchestrator/
│
├── app/
│   ├── api/
│   ├── engine/
│   ├── models/
│   ├── scheduler/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   ├── cli.py
│   ├── database.py
│   └── main.py
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── assets/
│       ├── services/
│       ├── App.jsx
│       └── App.css
│
├── tests/
├── docs/
│   ├── architecture.md
│   ├── api-documentation.md
│   └── database-design.md
│
├── reports/
│   └── test-report.md
│
├── screenshots/
├── .github/
│   └── workflows/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.12 or compatible Python version
- Node.js and npm
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone https://github.com/SaanviPanigrahi/PyFlow-Orchestrator.git
cd PyFlow-Orchestrator
```

### 2. Set up the Python environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure the database

Create a PostgreSQL database for the application.

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Configure the database credentials and connection details in `.env` according to your local PostgreSQL setup.

Do not commit your actual `.env` file.

### 4. Start the backend

From the project root:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

Health check:

```text
http://localhost:8000/health
```

### 5. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## Command-Line Interface

PyFlow Orchestrator includes a CLI for interacting with workflows.

Display available commands:

```bash
python -m app.cli --help
```

List workflows:

```bash
python -m app.cli workflows
```

Execute a workflow:

```bash
python -m app.cli run 14
```

Check execution status:

```bash
python -m app.cli status 14
```

View execution history:

```bash
python -m app.cli history
```

Replace the example workflow ID with an available workflow ID in your database.

## API Documentation

The backend provides REST API endpoints for:

- Workflow management
- Task management
- Task dependencies
- Workflow execution and controls
- Execution history
- Monitoring and failure alerts
- Workflow scheduling
- Historical backfills

Explore the available endpoints using Swagger UI:

`http://localhost:8000/docs`

Detailed API documentation is available in [`docs/api-documentation.md`](docs/api-documentation.md).

## Application Screenshots

### Dashboard

![Dashboard](screenshots/dashboard.png)

### Workflow Management

![Workflows](screenshots/workflows.png)

### Execution History and Gantt Monitoring

![Executions](screenshots/executions.png)

### Workflow Scheduler

![Scheduler](screenshots/scheduler.png)

### Historical Backfill

![Backfill](screenshots/backfill.png)

### Execution Logs

![Execution Logs](screenshots/execution-logs.png)

## Testing

The project includes automated backend tests covering:

- DAG creation and dependency validation
- Circular dependency detection
- Task execution order
- Parallel execution
- Retry policies and failure handling
- Database persistence
- Scheduling
- Historical backfills
- Workflow pause, resume and cancellation

Run the backend test suite:

```bash
pytest -v
```

Latest recorded test result:

| Metric | Result |
|---|---:|
| Total tests | 28 |
| Passed | 28 |
| Failed | 0 |
| Execution time | 9.19 seconds |

Frontend validation:

```bash
cd frontend
npm run lint
npm run build
```

Both commands completed successfully during the latest verification.

See [`reports/test-report.md`](reports/test-report.md) for the test report.

## Project Documentation

- [Architecture Documentation](docs/architecture.md)
- [API Documentation](docs/api-documentation.md)
- [Database Design](docs/database-design.md)
- [Test Report](reports/test-report.md)

## Docker and CI/CD

The repository includes:

- `Dockerfile` for backend containerization.
- `docker-compose.yml` for the application and PostgreSQL services.
- GitHub Actions workflow for Docker Compose validation and image builds.

The Docker build workflow is configured to run on pushes and pull requests to the main branch.

## Future Improvements

- Add authentication and role-based access control.
- Introduce event-based workflow triggers.
- Improve real-time monitoring and log streaming.
- Add more advanced scheduling options.
- Expand workflow metrics and performance monitoring.
- Explore distributed worker execution with Redis and Celery.

## Author

**Saanvi Panigrahi**

B.Tech – Computer Science and Engineering (Cyber Security)

## Repository

[GitHub – PyFlow Orchestrator](https://github.com/SaanviPanigrahi/PyFlow-Orchestrator)
