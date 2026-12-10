```mermaid
flowchart TD
    USER["User"]

    subgraph FRONTEND["Frontend Layer"]
        FE["React + Vite"]
        DASH["Dashboard and Monitoring"]
        FE --> DASH
    end

    subgraph BACKEND["Backend Layer - FastAPI"]
        MAIN["app/main.py"]
        API["Eight REST API Routers"]
        SCHEMA["Pydantic Schemas"]
        MAIN --> API
        API --> SCHEMA
    end

    subgraph SERVICES["Workflow Services"]
        LOADER["DAG Loader"]
        REGISTRY["Task Registry"]
        BACKFILL["Backfill Service"]
    end

    subgraph ENGINE["Workflow Execution Engine"]
        DAG["DAG Validation"]
        ORDER["Topological Sorting"]
        EXEC["Workflow Executor"]
        PAR["ThreadPoolExecutor"]
        RETRY["Exponential Backoff Retry"]
        CONTROL["Pause / Resume / Cancel"]
        HISTORY["Execution History"]

        DAG --> ORDER
        ORDER --> EXEC
        EXEC --> PAR
        EXEC --> RETRY
        EXEC --> CONTROL
        EXEC --> HISTORY
    end

    subgraph SCHEDULER["Scheduling Layer"]
        APS["APScheduler"]
        CRON["Cron-based Scheduling"]
        APS --> CRON
    end

    subgraph DATABASE["Persistence Layer"]
        ORM["SQLAlchemy ORM"]
        DB[("PostgreSQL")]
        ORM --> DB
    end

    USER --> FE
    DASH <-->|"REST API"| MAIN
    API --> LOADER
    API --> REGISTRY
    API --> BACKFILL
    LOADER --> DAG
    BACKFILL --> EXEC
    API --> EXEC
    API --> APS
    MAIN -->|"Application lifespan starts / stops"| APS
    CRON --> EXEC

    EXEC --> ORM
    HISTORY --> ORM
    API --> ORM
    APS --> ORM

    DB -->|"Stored runs, statuses and logs"| API

```
