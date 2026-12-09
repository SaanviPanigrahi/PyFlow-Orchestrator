
from collections import deque


class Task:
    def __init__(
        self,
        task_id,
        name,
        func=None,
        max_retries=0,
        retry_delay=1,
    ):
        self.task_id = task_id
        self.name = name
        self.func = func
        self.dependencies = []

        self.max_retries = max_retries
        self.retry_delay = retry_delay

        self.status = "PENDING"

    def add_dependency(self, task_id):
        if task_id not in self.dependencies:
            self.dependencies.append(task_id)


class DAG:
    def __init__(self, name="PyFlow Workflow"):
        self.name = name
        self.tasks = {}

    def add_task(self, task):
        if task.task_id in self.tasks:
            raise ValueError(
                f"Task {task.task_id} already exists"
            )

        self.tasks[task.task_id] = task

    def add_dependency(self, task_id, depends_on_task_id):
        if task_id not in self.tasks:
            raise ValueError(
                f"Task {task_id} does not exist"
            )

        if depends_on_task_id not in self.tasks:
            raise ValueError(
                f"Dependency task {depends_on_task_id} does not exist"
            )

        if task_id == depends_on_task_id:
            raise ValueError(
                "A task cannot depend on itself"
            )

        self.tasks[task_id].add_dependency(
            depends_on_task_id
        )

    def _build_graph(self):
        indegree = {
            task_id: 0
            for task_id in self.tasks
        }

        dependents = {
            task_id: []
            for task_id in self.tasks
        }

        for task_id, task in self.tasks.items():
            for dependency_id in task.dependencies:

                if dependency_id not in self.tasks:
                    raise ValueError(
                        f"Dependency {dependency_id} does not exist"
                    )

                indegree[task_id] += 1
                dependents[dependency_id].append(task_id)

        return indegree, dependents

    def get_execution_order(self):
        indegree, dependents = self._build_graph()

        queue = deque(
            task_id
            for task_id in self.tasks
            if indegree[task_id] == 0
        )

        execution_order = []

        while queue:
            current_task = queue.popleft()
            execution_order.append(current_task)

            for dependent_id in dependents[current_task]:
                indegree[dependent_id] -= 1

                if indegree[dependent_id] == 0:
                    queue.append(dependent_id)

        if len(execution_order) != len(self.tasks):
            raise ValueError(
                "Circular dependency detected!"
            )

        return execution_order

    def get_execution_levels(self):
        indegree, dependents = self._build_graph()

        current_level = deque(
            task_id
            for task_id in self.tasks
            if indegree[task_id] == 0
        )

        execution_levels = []
        processed_count = 0

        while current_level:
            level_tasks = list(current_level)
            execution_levels.append(level_tasks)

            next_level = deque()

            for task_id in level_tasks:
                processed_count += 1

                for dependent_id in dependents[task_id]:
                    indegree[dependent_id] -= 1

                    if indegree[dependent_id] == 0:
                        next_level.append(dependent_id)

            current_level = next_level

        if processed_count != len(self.tasks):
            raise ValueError(
                "Circular dependency detected!"
            )

        return execution_levels
