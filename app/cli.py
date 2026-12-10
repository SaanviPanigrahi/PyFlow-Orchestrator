
import argparse
import json
import os
import sys

import httpx


API_BASE_URL = os.getenv(
    "PYFLOW_API_URL",
    "http://127.0.0.1:8000"
)


def api_request(method, endpoint):
    """Send a request to the PyFlow backend."""

    try:
        response = httpx.request(
            method,
            f"{API_BASE_URL}{endpoint}",
            timeout=20.0,
        )

        data = response.json() if response.content else {}

        if response.is_error:
            detail = data.get("detail", response.text)
            print(f"Error: {detail}")
            sys.exit(1)

        return data

    except httpx.ConnectError:
        print(
            "Cannot connect to PyFlow backend. "
            "Start the FastAPI server first."
        )
        sys.exit(1)

    except httpx.TimeoutException:
        print("Request timed out.")
        sys.exit(1)


def display_result(data):
    """Display API response in readable JSON format."""

    print(json.dumps(data, indent=4, default=str))


def list_workflows(args):
    data = api_request("GET", "/workflows/")
    display_result(data)


def run_workflow(args):
    data = api_request(
        "POST",
        f"/workflows/{args.workflow_id}/execute",
    )
    display_result(data)


def workflow_status(args):
    data = api_request(
        "GET",
        f"/workflows/{args.workflow_id}/control-status",
    )
    display_result(data)


def execution_history(args):
    data = api_request("GET", "/workflows/runs/")
    display_result(data)


def main():
    parser = argparse.ArgumentParser(
        description="PyFlow Orchestrator Command Line Interface"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    workflows_parser = subparsers.add_parser(
        "workflows",
        help="List all workflows",
    )
    workflows_parser.set_defaults(func=list_workflows)

    run_parser = subparsers.add_parser(
        "run",
        help="Execute a workflow",
    )
    run_parser.add_argument(
        "workflow_id",
        type=int,
        help="Workflow ID",
    )
    run_parser.set_defaults(func=run_workflow)

    status_parser = subparsers.add_parser(
        "status",
        help="Get workflow execution status",
    )
    status_parser.add_argument(
        "workflow_id",
        type=int,
        help="Workflow ID",
    )
    status_parser.set_defaults(func=workflow_status)

    history_parser = subparsers.add_parser(
        "history",
        help="View workflow execution history",
    )
    history_parser.set_defaults(func=execution_history)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
