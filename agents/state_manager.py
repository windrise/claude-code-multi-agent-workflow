"""
State Manager for Multi-Agent Workflow System

Handles persistent state management across agent sessions and conversations.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum


class TaskStatus(Enum):
    """Task status enumeration."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


class WorkflowStatus(Enum):
    """Workflow status enumeration."""
    PLANNING = "planning"
    EXECUTING = "executing"
    TESTING = "testing"
    COMPLETED = "completed"
    FAILED = "failed"


class StateManager:
    """Manages persistent state for the multi-agent workflow system."""

    def __init__(self, state_dir: str = ".agent-state"):
        """
        Initialize state manager.

        Args:
            state_dir: Directory for state files
        """
        self.state_dir = state_dir
        self.workflow_file = os.path.join(state_dir, "current_workflow.json")
        self.task_queue_file = os.path.join(state_dir, "task_queue.json")
        self.metrics_file = os.path.join(state_dir, "metrics.json")

        # Ensure state directory exists
        os.makedirs(state_dir, exist_ok=True)
        os.makedirs(os.path.join(state_dir, "agent_outputs"), exist_ok=True)
        os.makedirs(os.path.join(state_dir, "session_logs"), exist_ok=True)

        # Load existing state
        self.workflow = self._load_workflow()
        self.task_queue = self._load_task_queue()
        self.metrics = self._load_metrics()

    def _load_workflow(self) -> Dict[str, Any]:
        """Load current workflow state."""
        if os.path.exists(self.workflow_file):
            with open(self.workflow_file, 'r') as f:
                return json.load(f)
        return {
            "id": None,
            "status": None,
            "created_at": None,
            "updated_at": None,
            "description": None,
            "agents": {},
            "context": {}
        }

    def _load_task_queue(self) -> List[Dict[str, Any]]:
        """Load task queue."""
        if os.path.exists(self.task_queue_file):
            with open(self.task_queue_file, 'r') as f:
                return json.load(f)
        return []

    def _load_metrics(self) -> Dict[str, Any]:
        """Load metrics."""
        if os.path.exists(self.metrics_file):
            with open(self.metrics_file, 'r') as f:
                return json.load(f)
        return {
            "total_workflows": 0,
            "completed_workflows": 0,
            "failed_workflows": 0,
            "total_tasks": 0,
            "completed_tasks": 0,
            "failed_tasks": 0,
            "agent_executions": {
                "manager": 0,
                "planner": 0,
                "actor": 0,
                "testor": 0
            }
        }

    def save_state(self) -> None:
        """Save all state to files."""
        # Save workflow
        with open(self.workflow_file, 'w') as f:
            json.dump(self.workflow, f, indent=2)

        # Save task queue
        with open(self.task_queue_file, 'w') as f:
            json.dump(self.task_queue, f, indent=2)

        # Save metrics
        with open(self.metrics_file, 'w') as f:
            json.dump(self.metrics, f, indent=2)

    def create_workflow(self, description: str, context: Dict[str, Any] = None) -> str:
        """
        Create a new workflow.

        Args:
            description: Workflow description
            context: Initial context

        Returns:
            Workflow ID
        """
        workflow_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.workflow = {
            "id": workflow_id,
            "status": WorkflowStatus.PLANNING.value,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "description": description,
            "agents": {
                "manager": {"executions": 0, "last_execution": None},
                "planner": {"executions": 0, "last_execution": None},
                "actor": {"executions": 0, "last_execution": None},
                "testor": {"executions": 0, "last_execution": None}
            },
            "context": context or {}
        }

        self.metrics["total_workflows"] += 1
        self.save_state()
        return workflow_id

    def update_workflow_status(self, status: WorkflowStatus) -> None:
        """
        Update workflow status.

        Args:
            status: New workflow status
        """
        self.workflow["status"] = status.value
        self.workflow["updated_at"] = datetime.now().isoformat()

        if status == WorkflowStatus.COMPLETED:
            self.metrics["completed_workflows"] += 1
        elif status == WorkflowStatus.FAILED:
            self.metrics["failed_workflows"] += 1

        self.save_state()

    def add_task(self, task: Dict[str, Any]) -> str:
        """
        Add a task to the queue.

        Args:
            task: Task definition

        Returns:
            Task ID
        """
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.task_queue)}"
        task_entry = {
            "id": task_id,
            "status": TaskStatus.PENDING.value,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            **task
        }

        self.task_queue.append(task_entry)
        self.metrics["total_tasks"] += 1
        self.save_state()
        return task_id

    def update_task_status(self, task_id: str, status: TaskStatus, result: Dict[str, Any] = None) -> None:
        """
        Update task status.

        Args:
            task_id: Task ID
            status: New status
            result: Task result (optional)
        """
        for task in self.task_queue:
            if task["id"] == task_id:
                task["status"] = status.value
                task["updated_at"] = datetime.now().isoformat()
                if result:
                    task["result"] = result

                if status == TaskStatus.COMPLETED:
                    self.metrics["completed_tasks"] += 1
                elif status == TaskStatus.FAILED:
                    self.metrics["failed_tasks"] += 1

                self.save_state()
                return

    def get_pending_tasks(self, agent: str = None) -> List[Dict[str, Any]]:
        """
        Get pending tasks, optionally filtered by agent.

        Args:
            agent: Agent name to filter by

        Returns:
            List of pending tasks
        """
        pending = [t for t in self.task_queue if t["status"] == TaskStatus.PENDING.value]
        if agent:
            pending = [t for t in pending if t.get("assigned_to") == agent]
        return pending

    def get_in_progress_tasks(self) -> List[Dict[str, Any]]:
        """Get tasks currently in progress."""
        return [t for t in self.task_queue if t["status"] == TaskStatus.IN_PROGRESS.value]

    def record_agent_execution(self, agent: str, task_id: str, result: Dict[str, Any]) -> None:
        """
        Record an agent execution.

        Args:
            agent: Agent name
            task_id: Task ID
            result: Execution result
        """
        # Update workflow agent stats
        if agent in self.workflow["agents"]:
            self.workflow["agents"][agent]["executions"] += 1
            self.workflow["agents"][agent]["last_execution"] = datetime.now().isoformat()

        # Update metrics
        if agent in self.metrics["agent_executions"]:
            self.metrics["agent_executions"][agent] += 1

        # Save agent output
        output_dir = os.path.join(self.state_dir, "agent_outputs", agent)
        os.makedirs(output_dir, exist_ok=True)

        output_file = os.path.join(output_dir, f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{task_id}.json")
        with open(output_file, 'w') as f:
            json.dump({
                "task_id": task_id,
                "agent": agent,
                "timestamp": datetime.now().isoformat(),
                "result": result
            }, f, indent=2)

        self.save_state()

    def get_workflow_context(self) -> Dict[str, Any]:
        """Get current workflow context."""
        return self.workflow.get("context", {})

    def update_workflow_context(self, updates: Dict[str, Any]) -> None:
        """
        Update workflow context.

        Args:
            updates: Context updates
        """
        if "context" not in self.workflow:
            self.workflow["context"] = {}
        self.workflow["context"].update(updates)
        self.workflow["updated_at"] = datetime.now().isoformat()
        self.save_state()

    def clear_completed_tasks(self) -> int:
        """
        Clear completed tasks from queue.

        Returns:
            Number of tasks cleared
        """
        original_count = len(self.task_queue)
        self.task_queue = [t for t in self.task_queue
                          if t["status"] not in [TaskStatus.COMPLETED.value, TaskStatus.FAILED.value]]
        cleared = original_count - len(self.task_queue)
        if cleared > 0:
            self.save_state()
        return cleared

    def get_summary(self) -> Dict[str, Any]:
        """
        Get system summary.

        Returns:
            Summary dictionary
        """
        return {
            "current_workflow": {
                "id": self.workflow.get("id"),
                "status": self.workflow.get("status"),
                "description": self.workflow.get("description")
            },
            "task_queue": {
                "total": len(self.task_queue),
                "pending": len(self.get_pending_tasks()),
                "in_progress": len(self.get_in_progress_tasks()),
                "completed": len([t for t in self.task_queue if t["status"] == TaskStatus.COMPLETED.value]),
                "failed": len([t for t in self.task_queue if t["status"] == TaskStatus.FAILED.value])
            },
            "metrics": self.metrics
        }

    def export_workflow(self, filepath: str) -> None:
        """
        Export current workflow to file.

        Args:
            filepath: Path to export file
        """
        export_data = {
            "workflow": self.workflow,
            "task_queue": self.task_queue,
            "metrics": self.metrics,
            "exported_at": datetime.now().isoformat()
        }

        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)

    def import_workflow(self, filepath: str) -> None:
        """
        Import workflow from file.

        Args:
            filepath: Path to import file
        """
        with open(filepath, 'r') as f:
            data = json.load(f)

        self.workflow = data.get("workflow", self.workflow)
        self.task_queue = data.get("task_queue", self.task_queue)
        self.metrics = data.get("metrics", self.metrics)
        self.save_state()