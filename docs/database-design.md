# PyFlow Orchestrator – Database Design

## 1. Overview

PyFlow Orchestrator uses PostgreSQL as its relational database and SQLAlchemy as its Object Relational Mapper (ORM).

The database stores workflow definitions, task information, task dependencies, execution history, execution logs, and scheduled workflows.

The database models are defined in `app/models/workflow.py`.

## 2. Database Tables

The application defines seven database tables.

### 2.1 workflows

Stores the main workflow information.

| Column | Data type | Description |
|---|---|---|
| id | Integer | Primary key |
| name | String(150) | Workflow name |
| description | Text | Optional workflow description |
| created_at | DateTime | Workflow creation timestamp |

### 2.2 tasks

Stores individual tasks associated with a workflow.

| Column | Data type | Description |
|---|---|---|
| id | Integer | Primary key |
| task_id | String(100) | Task identifier |
| name | String(150) | Task name |
| workflow_id | Integer | Foreign key referencing workflows.id |
| created_at | DateTime | Task creation timestamp |

### 2.3 task_dependencies

Stores dependency relationships between tasks.

| Column | Data type | Description |
|---|---|---|
| id | Integer | Primary key |
| task_id | Integer | Foreign key referencing tasks.id |
| depends_on_task_id | Integer | Foreign key referencing tasks.id |

A unique constraint prevents duplicate dependency pairs.

### 2.4 workflow_runs

Stores workflow execution history.

| Column | Data type | Description |
|---|---|---|
| id | Integer | Primary key |
| run_id | String(100) | Unique workflow run identifier |
| workflow_id | Integer | Foreign key referencing workflows.id |
| execution_date | Date | Optional execution date |
| trigger_type | String(30) | Execution trigger, default MANUAL |
| status | String(30) | Execution status |
| started_at | DateTime | Start timestamp |
| finished_at | DateTime | Optional finish timestamp |
| error_message | Text | Optional error details |

### 2.5 task_runs

Stores the execution details of individual tasks.

| Column | Data type | Description |
|---|---|---|
| id | Integer | Primary key |
| task_id | String(100) | Task identifier |
| workflow_run_id | Integer | Foreign key referencing workflow_runs.id |
| status | String(30) | Task execution status |
| attempts | Integer | Number of attempts, default 1 |
| started_at | DateTime | Optional start timestamp |
| finished_at | DateTime | Optional finish timestamp |
| error_message | Text | Optional error details |

### 2.6 execution_logs

Stores execution messages and error information.

| Column | Data type | Description |
|---|---|---|
| id | Integer | Primary key |
| workflow_run_id | Integer | Foreign key referencing workflow_runs.id |
| task_run_id | Integer | Optional foreign key referencing task_runs.id |
| level | String(20) | Log level, default INFO |
| message | Text | Log message |
| created_at | DateTime | Log creation timestamp |

### 2.7 scheduled_workflows

Stores scheduling information for workflows.

| Column | Data type | Description |
|---|---|---|
| id | Integer | Primary key |
| workflow_id | Integer | Foreign key referencing workflows.id |
| hour | Integer | Scheduled hour |
| minute | Integer | Scheduled minute |
| is_active | Boolean | Whether the schedule is active |
| created_at | DateTime | Schedule creation timestamp |

## 3. Entity Relationship Diagram

The following diagram represents the foreign-key relationships defined in the SQLAlchemy models.

```mermaid
erDiagram
    workflows ||--o{ tasks : contains
    workflows ||--o{ workflow_runs : has
    workflows ||--o{ scheduled_workflows : schedules

    tasks ||--o{ task_dependencies : "source task"
    tasks ||--o{ task_dependencies : "dependency task"

    workflow_runs ||--o{ task_runs : contains
    workflow_runs ||--o{ execution_logs : records
    task_runs o|--o{ execution_logs : generates

    workflows {
        int id PK
        string name
        text description
        datetime created_at
    }

    tasks {
        int id PK
        string task_id
        string name
        int workflow_id FK
        datetime created_at
    }

    task_dependencies {
        int id PK
        int task_id FK
        int depends_on_task_id FK
    }

    workflow_runs {
        int id PK
        string run_id UK
        int workflow_id FK
        date execution_date
        string trigger_type
        string status
        datetime started_at
        datetime finished_at
        text error_message
    }

    task_runs {
        int id PK
        string task_id
        int workflow_run_id FK
        string status
        int attempts
        datetime started_at
        datetime finished_at
        text error_message
    }

    execution_logs {
        int id PK
        int workflow_run_id FK
        int task_run_id FK
        string level
        text message
        datetime created_at
    }

    scheduled_workflows {
        int id PK
        int workflow_id FK
        int hour
        int minute
        boolean is_active
        datetime created_at
    }
```

## 4. Relationships

- One workflow can contain multiple tasks.
- One workflow can have multiple execution runs.
- One workflow can have multiple scheduled workflow records.
- Tasks can depend on other tasks through the task_dependencies table.
- One workflow run can contain multiple task runs.
- One workflow run can have multiple execution log entries.
- An execution log can optionally reference a task run.

## 5. Database Technology

- Database: PostgreSQL
- ORM: SQLAlchemy
- Database connection and session management: `app/database.py`
- Model definitions: `app/models/workflow.py`

## 6. Conclusion

The database design supports workflow management, task dependency tracking, execution history, retry tracking, logging, and scheduled execution. These tables provide the persistent storage required by the PyFlow Orchestrator platform.