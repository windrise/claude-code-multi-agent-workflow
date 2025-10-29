# Manager Command

Start a new workflow with the Manager agent. The Manager will coordinate task decomposition, delegation, and workflow orchestration.

## Usage
`/manager "task description" [parameters]`

## Example
```
/manager "Continue GPU optimization work" priority=high category=gpu
```

## Actions

The Manager agent will:
1. Analyze the task and create a workflow
2. Request the Planner to create detailed implementation plans
3. Decompose the task into subtasks
4. Assign tasks to appropriate agents (Actor for execution, Testor for validation)
5. Track progress and update documentation in doc/manager/
6. Coordinate multi-agent workflows

## Python Implementation

```python
import sys
sys.path.append('/home/deepflame/openfoam-docker')
from agents.manager import ManagerAgent

# Initialize and execute
manager = ManagerAgent()
task = {
    "action": "start_workflow",
    "description": "{task_description}",
    "parameters": {parameters}
}
result = manager.execute(task)
print(result)
```

## Documentation
All Manager outputs will be saved to:
- `doc/manager/todos.md` - Current TODO list
- `doc/manager/workflow_status.json` - Workflow status
- `doc/manager/progress_*.md` - Progress reports