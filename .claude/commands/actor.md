# Actor Command

Execute tasks strictly according to detailed plans with the Actor agent.

## Usage
`/actor execute <plan_id>`
`/actor validate <plan_id>`

## Examples
```
/actor execute execution_20241029_123456
/actor validate plan_20241029_123456
```

## Actions

The Actor agent will:
1. Validate that plans are sufficiently detailed for execution
2. Execute commands exactly as specified
3. Implement code according to specifications
4. Modify files based on explicit instructions
5. Document all actions taken
6. Reject ambiguous or incomplete tasks

## Important Notes
- Actor requires DETAILED, EXPLICIT instructions
- Will reject tasks that require decision-making
- Operates in safe mode by default (destructive operations blocked)
- All actions are logged and documented

## Python Implementation

```python
import sys
sys.path.append('/home/deepflame/openfoam-docker')
from agents.actor import ActorAgent

# Initialize and execute
actor = ActorAgent()
task = {
    "action": "execute",
    "plan_id": "{plan_id}"
}
result = actor.execute(task)
print(result)
```

## Documentation
All Actor outputs will be saved to:
- `doc/actor/implementation_log.md` - Implementation details
- `doc/actor/execution_details.md` - Current execution status
- `doc/actor/execution_*.md` - Timestamped execution logs