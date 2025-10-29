"""
Manager Agent for Multi-Agent Workflow System

The Manager agent coordinates task decomposition, delegation, and workflow orchestration.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from agents.base import BaseAgent
from agents.state_manager import StateManager, TaskStatus, WorkflowStatus
from agents.logger import AgentLogger
from agents.command_router import CommandRouter


class ManagerAgent(BaseAgent):
    """Manager agent responsible for workflow coordination."""

    def __init__(self):
        """Initialize Manager agent."""
        super().__init__("manager", "doc/manager")
        self.state_manager = StateManager()
        self.logger = AgentLogger("manager")
        self.command_router = CommandRouter()

        # Initialize documentation files
        self._init_docs()

    def _init_docs(self):
        """Initialize manager documentation files."""
        # Create todos.md if it doesn't exist
        todos_file = os.path.join(self.doc_dir, "todos.md")
        if not os.path.exists(todos_file):
            self.write_document("todos.md", "# Manager TODOs\n\n## Current Workflow\n\n## Tasks\n")

        # Create workflow_status.json
        status_file = os.path.join(self.doc_dir, "workflow_status.json")
        if not os.path.exists(status_file):
            self.write_document("workflow_status.json", json.dumps({
                "current_workflow": None,
                "active_tasks": [],
                "completed_tasks": [],
                "blocked_tasks": []
            }, indent=2))

    def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute manager task.

        Args:
            task: Task definition
            context: Additional context

        Returns:
            Execution result
        """
        self.logger.log_action(f"Manager executing task: {task.get('action')}", "started")

        action = task.get("action")
        result = {}

        try:
            if action == "start_workflow":
                result = self._start_workflow(task, context)
            elif action == "decompose_task":
                result = self._decompose_task(task, context)
            elif action == "assign_task":
                result = self._assign_task(task, context)
            elif action == "check_progress":
                result = self._check_progress()
            elif action == "update_todos":
                result = self._update_todos()
            elif action == "coordinate_agents":
                result = self._coordinate_agents(task, context)
            else:
                result = {"status": "error", "message": f"Unknown action: {action}"}

            self.logger.log_action(f"Manager task: {task.get('action')}", "completed", result)
        except Exception as e:
            self.logger.error(f"Manager execution failed: {str(e)}")
            result = {"status": "error", "message": str(e)}

        return result

    def validate_task(self, task: Dict[str, Any]) -> bool:
        """
        Validate if task can be executed.

        Args:
            task: Task to validate

        Returns:
            True if valid, False otherwise
        """
        required_fields = ["action"]
        for field in required_fields:
            if field not in task:
                self.logger.warning(f"Missing required field: {field}")
                return False

        valid_actions = ["start_workflow", "decompose_task", "assign_task",
                        "check_progress", "update_todos", "coordinate_agents"]
        if task["action"] not in valid_actions:
            self.logger.warning(f"Invalid action: {task['action']}")
            return False

        return True

    def _start_workflow(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Start a new workflow.

        Args:
            task: Task definition with workflow description
            context: Initial context

        Returns:
            Result with workflow ID
        """
        description = task.get("description", "Unnamed workflow")
        parameters = task.get("parameters", {})

        # Create workflow in state manager
        workflow_id = self.state_manager.create_workflow(description, context or {})

        # Update workflow status document
        status = {
            "current_workflow": workflow_id,
            "description": description,
            "parameters": parameters,
            "started_at": datetime.now().isoformat(),
            "status": "planning",
            "active_tasks": [],
            "completed_tasks": [],
            "blocked_tasks": []
        }
        self.write_document("workflow_status.json", json.dumps(status, indent=2))

        # Create initial TODOs document
        todos_content = f"""# Manager TODOs

## Current Workflow: {workflow_id}

**Description:** {description}
**Started:** {datetime.now().isoformat()}
**Status:** Planning

## Tasks

### 1. Planning Phase
- [ ] Request Planner to create implementation plan
- [ ] Review and optimize plan
- [ ] Create detailed execution tasks

### 2. Execution Phase
- [ ] Assign tasks to Actor agents
- [ ] Monitor execution progress
- [ ] Handle any blockers

### 3. Testing Phase
- [ ] Assign tests to Testor agents
- [ ] Review test results
- [ ] Document outcomes

## Notes
- Workflow ID: {workflow_id}
- Parameters: {json.dumps(parameters, indent=2)}
"""
        self.write_document("todos.md", todos_content)

        self.logger.info(f"Started workflow: {workflow_id}", {"workflow_id": workflow_id})

        return {
            "status": "success",
            "workflow_id": workflow_id,
            "message": f"Workflow '{description}' started successfully",
            "next_steps": ["Create implementation plan", "Decompose into tasks"]
        }

    def _decompose_task(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Decompose a high-level task into subtasks.

        Args:
            task: Task to decompose
            context: Task context

        Returns:
            Result with subtask list
        """
        description = task.get("description", "")
        complexity = task.get("complexity", "medium")

        # Simple task decomposition logic (would be more sophisticated in real implementation)
        subtasks = []

        if "gpu" in description.lower() or "cuda" in description.lower():
            subtasks.extend([
                {"type": "analysis", "description": "Analyze current CPU implementation"},
                {"type": "design", "description": "Design GPU architecture"},
                {"type": "implementation", "description": "Implement CUDA kernels"},
                {"type": "integration", "description": "Integrate with OpenFOAM"},
                {"type": "testing", "description": "Test GPU implementation"},
                {"type": "benchmarking", "description": "Benchmark performance"}
            ])
        else:
            subtasks.extend([
                {"type": "planning", "description": "Create detailed plan"},
                {"type": "implementation", "description": "Implement solution"},
                {"type": "testing", "description": "Test implementation"}
            ])

        # Add subtasks to state manager
        task_ids = []
        for subtask in subtasks:
            task_id = self.state_manager.add_task({
                "type": subtask["type"],
                "description": subtask["description"],
                "parent_task": task.get("id"),
                "assigned_to": None
            })
            task_ids.append(task_id)
            subtask["id"] = task_id

        # Document the decomposition
        decomposition_doc = f"""# Task Decomposition

**Original Task:** {description}
**Complexity:** {complexity}
**Decomposed:** {datetime.now().isoformat()}

## Subtasks

"""
        for i, subtask in enumerate(subtasks, 1):
            decomposition_doc += f"{i}. **{subtask['type'].title()}**: {subtask['description']} (ID: {subtask['id']})\n"

        self.write_document(f"decomposition_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md", decomposition_doc)

        return {
            "status": "success",
            "subtasks": subtasks,
            "task_count": len(subtasks),
            "message": f"Task decomposed into {len(subtasks)} subtasks"
        }

    def _assign_task(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Assign a task to an appropriate agent.

        Args:
            task: Task with assignment details
            context: Task context

        Returns:
            Assignment result
        """
        task_id = task.get("task_id")
        agent_name = task.get("assign_to")

        if not task_id or not agent_name:
            return {"status": "error", "message": "Missing task_id or agent assignment"}

        # Update task assignment
        self.state_manager.update_task_status(task_id, TaskStatus.IN_PROGRESS)

        # Create context for assigned agent
        agent_context = {
            "task_id": task_id,
            "assigned_by": "manager",
            "assigned_at": datetime.now().isoformat(),
            "workflow_id": self.state_manager.workflow.get("id"),
            "parent_context": context or {}
        }

        # Document the assignment
        assignment_doc = f"""## Task Assignment

- **Task ID:** {task_id}
- **Assigned To:** {agent_name}
- **Assigned At:** {datetime.now().isoformat()}
- **Context:** {json.dumps(agent_context, indent=2)}
"""
        self.write_document("assignments.md", assignment_doc, append=True)

        self.logger.info(f"Assigned task {task_id} to {agent_name}")

        return {
            "status": "success",
            "task_id": task_id,
            "assigned_to": agent_name,
            "context": agent_context,
            "message": f"Task {task_id} assigned to {agent_name}"
        }

    def _check_progress(self) -> Dict[str, Any]:
        """
        Check workflow progress.

        Returns:
            Progress summary
        """
        summary = self.state_manager.get_summary()

        # Update workflow status document
        status_doc = {
            "current_workflow": summary["current_workflow"],
            "task_summary": summary["task_queue"],
            "metrics": summary["metrics"],
            "last_updated": datetime.now().isoformat()
        }

        self.write_document("workflow_status.json", json.dumps(status_doc, indent=2))

        # Generate progress report
        progress_report = f"""# Progress Report

**Generated:** {datetime.now().isoformat()}

## Workflow Status
- **ID:** {summary['current_workflow']['id']}
- **Status:** {summary['current_workflow']['status']}
- **Description:** {summary['current_workflow']['description']}

## Task Queue
- **Total Tasks:** {summary['task_queue']['total']}
- **Pending:** {summary['task_queue']['pending']}
- **In Progress:** {summary['task_queue']['in_progress']}
- **Completed:** {summary['task_queue']['completed']}
- **Failed:** {summary['task_queue']['failed']}

## Agent Executions
"""
        for agent, count in summary['metrics']['agent_executions'].items():
            progress_report += f"- **{agent.title()}:** {count} executions\n"

        self.write_document(f"progress_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md", progress_report)

        return {
            "status": "success",
            "summary": summary,
            "message": "Progress check completed"
        }

    def _update_todos(self) -> Dict[str, Any]:
        """
        Update TODO list based on current state.

        Returns:
            Update result
        """
        # Get current state
        summary = self.state_manager.get_summary()
        pending_tasks = self.state_manager.get_pending_tasks()
        in_progress_tasks = self.state_manager.get_in_progress_tasks()

        # Generate updated TODOs
        todos_content = f"""# Manager TODOs

**Last Updated:** {datetime.now().isoformat()}

## Current Workflow: {summary['current_workflow']['id']}

**Status:** {summary['current_workflow']['status']}
**Description:** {summary['current_workflow']['description']}

## Active Tasks ({len(in_progress_tasks)})

"""
        for task in in_progress_tasks:
            todos_content += f"- [ ] {task['id']}: {task.get('description', 'No description')}\n"

        todos_content += f"\n## Pending Tasks ({len(pending_tasks)})\n\n"
        for task in pending_tasks:
            todos_content += f"- [ ] {task['id']}: {task.get('description', 'No description')}\n"

        todos_content += f"""

## Completed Tasks ({summary['task_queue']['completed']})

See workflow_status.json for full list.

## Statistics
- Total Workflows: {summary['metrics']['total_workflows']}
- Completed Workflows: {summary['metrics']['completed_workflows']}
- Failed Workflows: {summary['metrics']['failed_workflows']}
"""

        self.write_document("todos.md", todos_content)

        return {
            "status": "success",
            "active_tasks": len(in_progress_tasks),
            "pending_tasks": len(pending_tasks),
            "message": "TODOs updated successfully"
        }

    def _coordinate_agents(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Coordinate multiple agents for complex tasks.

        Args:
            task: Coordination task
            context: Task context

        Returns:
            Coordination result
        """
        agents_involved = task.get("agents", [])
        coordination_type = task.get("type", "sequential")

        coordination_plan = {
            "type": coordination_type,
            "agents": agents_involved,
            "created_at": datetime.now().isoformat(),
            "steps": []
        }

        if coordination_type == "sequential":
            # Sequential execution plan
            for i, agent in enumerate(agents_involved):
                coordination_plan["steps"].append({
                    "order": i + 1,
                    "agent": agent,
                    "depends_on": agents_involved[i-1] if i > 0 else None
                })
        elif coordination_type == "parallel":
            # Parallel execution plan
            for agent in agents_involved:
                coordination_plan["steps"].append({
                    "order": 1,
                    "agent": agent,
                    "depends_on": None
                })

        # Document coordination plan
        self.write_document(
            f"coordination_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            json.dumps(coordination_plan, indent=2)
        )

        return {
            "status": "success",
            "plan": coordination_plan,
            "message": f"Coordination plan created for {len(agents_involved)} agents"
        }

    def get_workflow_status(self) -> Dict[str, Any]:
        """
        Get detailed workflow status.

        Returns:
            Workflow status
        """
        return self.state_manager.get_summary()

    def handle_command(self, command_text: str) -> Dict[str, Any]:
        """
        Handle a slash command.

        Args:
            command_text: Command text

        Returns:
            Command result
        """
        parsed = self.command_router.parse_command(command_text)
        if not parsed:
            return {"status": "error", "message": "Invalid command"}

        if parsed["agent"] != "manager":
            return {"status": "error", "message": f"Command for {parsed['agent']}, not manager"}

        # Create task from parsed command
        task = {
            "action": parsed["action"],
            **{k: v for k, v in parsed.items() if k not in ["agent", "timestamp"]}
        }

        return self.execute(task)