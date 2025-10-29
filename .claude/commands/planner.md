# Planner Command

Create detailed implementation plans and test strategies with the Planner agent.

## Usage
`/planner create-plan "description" [requirements] [constraints]`
`/planner optimize-plan <plan_id>`
`/planner test-strategy "target"`

## Examples
```
/planner create-plan "Implement GPU k-epsilon turbulence model"
/planner optimize-plan plan_20241029_123456
/planner test-strategy "GPU matrix operations"
```

## Actions

The Planner agent will:
1. Analyze requirements and constraints
2. Create detailed, step-by-step implementation plans
3. Design comprehensive test strategies
4. Identify dependencies and risks
5. Create executable instructions for the Actor agent
6. Optimize existing plans for efficiency

## Python Implementation

```python
import sys
sys.path.append('/home/deepflame/openfoam-docker')
from agents.planner import PlannerAgent

# Initialize and execute
planner = PlannerAgent()
task = {
    "action": "create_plan",
    "description": "{description}",
    "requirements": [],
    "constraints": []
}
result = planner.execute(task)
print(result)
```

## Documentation
All Planner outputs will be saved to:
- `doc/planner/current_plan.md` - Current active plan
- `doc/planner/test_strategy.md` - Test strategy
- `doc/planner/plan_*.md` - Timestamped plan documents
- `doc/planner/execution_*.md` - Detailed execution steps for Actor