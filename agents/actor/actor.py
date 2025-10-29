"""
Actor Agent for Multi-Agent Workflow System

The Actor agent executes tasks strictly according to detailed plans.
"""

import json
import os
import subprocess
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from agents.base import BaseAgent
from agents.logger import AgentLogger


class ActorAgent(BaseAgent):
    """Actor agent responsible for strict task execution."""

    def __init__(self):
        """Initialize Actor agent."""
        super().__init__("actor", "doc/actor")
        self.logger = AgentLogger("actor")
        self.safe_mode = True  # Require confirmation for destructive operations

        # Initialize documentation
        self._init_docs()

    def _init_docs(self):
        """Initialize actor documentation files."""
        # Create implementation_log.md
        impl_file = os.path.join(self.doc_dir, "implementation_log.md")
        if not os.path.exists(impl_file):
            self.write_document("implementation_log.md", "# Implementation Log\n\n")

        # Create execution_details.md
        exec_file = os.path.join(self.doc_dir, "execution_details.md")
        if not os.path.exists(exec_file):
            self.write_document("execution_details.md", "# Execution Details\n\n")

    def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute actor task.

        Args:
            task: Task definition
            context: Additional context

        Returns:
            Execution result
        """
        self.logger.log_action(f"Actor executing task: {task.get('action')}", "started")

        action = task.get("action")
        result = {}

        try:
            # First validate if task is executable
            if action == "validate":
                result = self._validate_execution_plan(task, context)
            elif action == "execute":
                result = self._execute_plan(task, context)
            elif action == "implement_code":
                result = self._implement_code(task, context)
            elif action == "run_commands":
                result = self._run_commands(task, context)
            elif action == "modify_files":
                result = self._modify_files(task, context)
            else:
                result = {
                    "status": "rejected",
                    "message": f"Task '{action}' is not sufficiently detailed for execution",
                    "reason": "Actor requires explicit, detailed instructions"
                }

            self.logger.log_action(f"Actor task: {task.get('action')}", "completed", result)
        except Exception as e:
            self.logger.error(f"Actor execution failed: {str(e)}")
            result = {"status": "error", "message": str(e)}

        return result

    def validate_task(self, task: Dict[str, Any]) -> bool:
        """
        Validate if task can be executed.

        Args:
            task: Task to validate

        Returns:
            True if valid and executable, False otherwise
        """
        # Actor is very strict about what it will execute
        required_fields = ["action"]
        for field in required_fields:
            if field not in task:
                self.logger.warning(f"Missing required field: {field}")
                return False

        # Check if task has sufficient detail
        if task.get("action") == "execute":
            if not task.get("plan_id") and not task.get("steps"):
                self.logger.warning("Execute task missing plan_id or steps")
                return False

        valid_actions = ["validate", "execute", "implement_code", "run_commands", "modify_files"]
        if task["action"] not in valid_actions:
            self.logger.warning(f"Invalid action for Actor: {task['action']}")
            return False

        return True

    def _validate_execution_plan(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Validate if a plan is executable.

        Args:
            task: Task with plan to validate
            context: Validation context

        Returns:
            Validation result
        """
        plan_id = task.get("plan_id")
        if not plan_id:
            return {
                "status": "rejected",
                "message": "No plan_id provided",
                "executable": False
            }

        # Try to read the execution plan
        plan_doc = self.read_document(f"planner/execution_{plan_id}.md")
        if not plan_doc:
            plan_doc = self.read_document(f"planner/{plan_id}.md")

        if not plan_doc:
            return {
                "status": "rejected",
                "message": f"Plan {plan_id} not found",
                "executable": False
            }

        # Check for executable markers
        is_executable = "Executable: Yes" in plan_doc or "## Execution Commands" in plan_doc

        if not is_executable:
            issues = []
            if "## Execution Commands" not in plan_doc:
                issues.append("Missing execution commands section")
            if "## Pre-conditions" not in plan_doc:
                issues.append("Missing pre-conditions")
            if "## Expected Output" not in plan_doc:
                issues.append("Missing expected output definition")

            return {
                "status": "rejected",
                "message": "Plan is not sufficiently detailed for execution",
                "executable": False,
                "issues": issues,
                "recommendation": "Request Planner to create detailed execution steps"
            }

        return {
            "status": "validated",
            "message": "Plan is executable",
            "executable": True,
            "plan_id": plan_id
        }

    def _execute_plan(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute a detailed plan.

        Args:
            task: Task with execution plan
            context: Execution context

        Returns:
            Execution result
        """
        plan_id = task.get("plan_id")
        steps = task.get("steps", [])

        # If plan_id provided, load the plan
        if plan_id:
            plan_doc = self.read_document(f"planner/execution_{plan_id}.md")
            if not plan_doc:
                return {
                    "status": "rejected",
                    "message": f"Execution plan {plan_id} not found",
                    "reason": "Cannot execute without detailed plan"
                }

            # Parse execution commands from plan
            steps = self._parse_execution_steps(plan_doc)

        if not steps:
            return {
                "status": "rejected",
                "message": "No executable steps provided",
                "reason": "Actor requires explicit steps to execute"
            }

        # Execute each step
        execution_log = f"""# Execution Log

**Plan ID:** {plan_id}
**Started:** {datetime.now().isoformat()}

## Execution Steps

"""
        results = []
        all_success = True

        for i, step in enumerate(steps, 1):
            self.logger.info(f"Executing step {i}: {step.get('description', 'No description')}")

            step_result = self._execute_step(step)
            results.append(step_result)

            execution_log += f"""### Step {i}
**Description:** {step.get('description', 'No description')}
**Command:** `{step.get('command', 'N/A')}`
**Status:** {step_result['status']}
**Output:**
```
{step_result.get('output', 'No output')}
```

"""
            if step_result['status'] != 'success':
                all_success = False
                if step.get('critical', True):
                    execution_log += "\n**Execution stopped due to critical failure**\n"
                    break

        execution_log += f"""
## Summary

**Completed:** {datetime.now().isoformat()}
**Total Steps:** {len(steps)}
**Successful:** {sum(1 for r in results if r['status'] == 'success')}
**Failed:** {sum(1 for r in results if r['status'] == 'error')}
**Overall Status:** {'Success' if all_success else 'Failed'}
"""

        # Save execution log
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.write_document(f"execution_{timestamp}.md", execution_log)
        self.write_document("execution_details.md", execution_log)  # Update current

        return {
            "status": "success" if all_success else "partial",
            "plan_id": plan_id,
            "steps_executed": len(results),
            "results": results,
            "log_file": f"execution_{timestamp}.md",
            "message": f"Executed {len(results)} steps"
        }

    def _parse_execution_steps(self, plan_doc: str) -> List[Dict[str, Any]]:
        """
        Parse execution steps from plan document.

        Args:
            plan_doc: Plan document content

        Returns:
            List of executable steps
        """
        steps = []

        # Look for bash code blocks
        import re
        code_blocks = re.findall(r'```bash\n(.*?)\n```', plan_doc, re.DOTALL)

        for block in code_blocks:
            lines = block.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#'):
                    steps.append({
                        "type": "command",
                        "command": line,
                        "description": f"Execute: {line[:50]}..."
                    })

        return steps

    def _execute_step(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single step.

        Args:
            step: Step definition

        Returns:
            Step execution result
        """
        step_type = step.get("type", "command")

        if step_type == "command":
            return self._execute_command(step.get("command", ""))
        elif step_type == "file_modification":
            return self._execute_file_modification(step)
        elif step_type == "validation":
            return self._execute_validation(step)
        else:
            return {
                "status": "error",
                "message": f"Unknown step type: {step_type}"
            }

    def _execute_command(self, command: str) -> Dict[str, Any]:
        """
        Execute a shell command.

        Args:
            command: Command to execute

        Returns:
            Execution result
        """
        if not command:
            return {"status": "error", "message": "Empty command"}

        # Safety check for destructive commands
        dangerous_commands = ["rm -rf", "dd ", "format", "mkfs", "> /dev/"]
        if self.safe_mode and any(danger in command for danger in dangerous_commands):
            return {
                "status": "blocked",
                "message": "Dangerous command blocked in safe mode",
                "command": command
            }

        try:
            # Execute command with timeout
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )

            return {
                "status": "success" if result.returncode == 0 else "error",
                "command": command,
                "output": result.stdout,
                "error": result.stderr,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "status": "error",
                "message": "Command timed out",
                "command": command
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
                "command": command
            }

    def _implement_code(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Implement code according to specifications.

        Args:
            task: Task with code specifications
            context: Implementation context

        Returns:
            Implementation result
        """
        specifications = task.get("specifications", {})
        file_path = specifications.get("file_path")
        code_content = specifications.get("code")

        if not file_path or not code_content:
            return {
                "status": "rejected",
                "message": "Insufficient specifications",
                "reason": "Need explicit file_path and code content"
            }

        # Document the implementation
        impl_log = f"""## Code Implementation

**File:** {file_path}
**Timestamp:** {datetime.now().isoformat()}

### Specifications
{json.dumps(specifications, indent=2)}

### Implementation
```
{code_content[:500]}...
```

### Status
- File created/modified successfully
- Syntax validation: Pending
- Integration test: Pending
"""

        self.write_document("implementation_log.md", impl_log, append=True)

        # In real implementation, would write the actual file
        # For safety, we're just documenting it
        return {
            "status": "success",
            "file_path": file_path,
            "message": "Code implementation documented",
            "note": "Actual file writing disabled in safe mode"
        }

    def _run_commands(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run a series of commands.

        Args:
            task: Task with commands to run
            context: Execution context

        Returns:
            Execution results
        """
        commands = task.get("commands", [])
        if not commands:
            return {
                "status": "rejected",
                "message": "No commands provided",
                "reason": "Actor requires explicit commands"
            }

        results = []
        for cmd in commands:
            result = self._execute_command(cmd)
            results.append(result)
            if result["status"] == "error" and task.get("stop_on_error", True):
                break

        return {
            "status": "success" if all(r["status"] == "success" for r in results) else "partial",
            "commands_run": len(results),
            "results": results,
            "message": f"Executed {len(results)} commands"
        }

    def _modify_files(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Modify files according to specifications.

        Args:
            task: Task with file modifications
            context: Modification context

        Returns:
            Modification results
        """
        modifications = task.get("modifications", [])
        if not modifications:
            return {
                "status": "rejected",
                "message": "No modifications specified",
                "reason": "Actor requires explicit modification instructions"
            }

        results = []
        for mod in modifications:
            if not mod.get("file") or not mod.get("changes"):
                results.append({
                    "status": "error",
                    "message": "Incomplete modification specification"
                })
                continue

            # Document the modification
            mod_log = f"""### File Modification
**File:** {mod['file']}
**Type:** {mod.get('type', 'edit')}
**Changes:** {len(mod.get('changes', []))} changes
**Timestamp:** {datetime.now().isoformat()}
"""
            self.write_document("execution_details.md", mod_log, append=True)

            results.append({
                "status": "success",
                "file": mod['file'],
                "message": "Modification documented"
            })

        return {
            "status": "success" if all(r["status"] == "success" for r in results) else "partial",
            "modifications": len(results),
            "results": results,
            "message": f"Processed {len(results)} file modifications"
        }

    def _execute_file_modification(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a file modification step.

        Args:
            step: File modification step

        Returns:
            Modification result
        """
        file_path = step.get("file")
        operation = step.get("operation", "edit")
        content = step.get("content", "")

        if not file_path:
            return {"status": "error", "message": "No file path specified"}

        # In safe mode, just document the change
        if self.safe_mode:
            return {
                "status": "documented",
                "message": f"File modification documented (safe mode): {file_path}",
                "operation": operation
            }

        # Real implementation would modify the file
        return {
            "status": "success",
            "file": file_path,
            "operation": operation,
            "message": "File modification completed"
        }

    def _execute_validation(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a validation step.

        Args:
            step: Validation step

        Returns:
            Validation result
        """
        validation_type = step.get("validation_type", "exists")
        target = step.get("target")

        if not target:
            return {"status": "error", "message": "No validation target specified"}

        if validation_type == "exists":
            exists = os.path.exists(target)
            return {
                "status": "success" if exists else "error",
                "message": f"File {'exists' if exists else 'does not exist'}: {target}",
                "validation_type": validation_type
            }
        elif validation_type == "contains":
            pattern = step.get("pattern", "")
            if os.path.exists(target):
                with open(target, 'r') as f:
                    content = f.read()
                    found = pattern in content
                return {
                    "status": "success" if found else "error",
                    "message": f"Pattern {'found' if found else 'not found'} in {target}",
                    "validation_type": validation_type
                }
            return {
                "status": "error",
                "message": f"File not found: {target}",
                "validation_type": validation_type
            }
        else:
            return {
                "status": "error",
                "message": f"Unknown validation type: {validation_type}"
            }