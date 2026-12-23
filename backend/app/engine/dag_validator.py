from collections import deque

def validate_dag(tasks):
    task_names = [task.name for task in tasks]

    if len(task_names) != len(set(task_names)):
        raise ValueError("Duplicate task names are not allowed")

    task_map = {task.name: task for task in tasks}

    indegree = {name: 0 for name in task_names}
    graph = {name: [] for name in task_names}

    for task in tasks:
        for dependency in task.dependencies:

            if dependency not in task_map:
                raise ValueError(
                    f"Unknown dependency: {dependency}"
                )

            if dependency == task.name:
                raise ValueError(
                    f"Task cannot depend on itself: {task.name}"
                )

            graph[dependency].append(task.name)
            indegree[task.name] += 1

    queue = deque(
        name for name, degree in indegree.items()
        if degree == 0
    )

    visited = 0

    while queue:
        current = queue.popleft()
        visited += 1

        for dependent in graph[current]:
            indegree[dependent] -= 1

            if indegree[dependent] == 0:
                queue.append(dependent)

    if visited != len(tasks):
        raise ValueError("Circular dependency detected")

    return True
