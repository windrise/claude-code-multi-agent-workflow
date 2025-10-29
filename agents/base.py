"""
Base Agent Class for Multi-Agent Workflow System

This provides the foundation for all agents in the system.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Base class for all agents in the multi-agent workflow system."""

    def __init__(self, name: str, doc_dir: str = None):
        """
        Initialize base agent.

        Args:
            name: Agent name (manager, planner, actor, testor)
            doc_dir: Documentation directory path
        """
        self.name = name
        self.doc_dir = doc_dir or f"doc/{name}"
        self.state_file = f".agent-state/{name}_state.json"
        self.context = {}
        self.outputs = []

        # Ensure directories exist
        os.makedirs(self.doc_dir, exist_ok=True)
        os.makedirs(os.path.dirname(self.state_file), exist_ok=True)

    @abstractmethod
    def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute the agent's primary task.

        Args:
            task: Task definition with parameters
            context: Additional context from manager

        Returns:
            Result dictionary with status and outputs
        """
        pass

    @abstractmethod
    def validate_task(self, task: Dict[str, Any]) -> bool:
        """
        Validate if the task can be executed by this agent.

        Args:
            task: Task definition to validate

        Returns:
            True if task is valid, False otherwise
        """
        pass

    def save_state(self) -> None:
        """Save current agent state to file."""
        state = {
            "name": self.name,
            "timestamp": datetime.now().isoformat(),
            "context": self.context,
            "outputs": self.outputs
        }

        with open(self.state_file, 'w') as f:
            json.dump(state, f, indent=2)

    def load_state(self) -> Dict[str, Any]:
        """Load agent state from file."""
        if os.path.exists(self.state_file):
            with open(self.state_file, 'r') as f:
                return json.load(f)
        return {}

    def write_document(self, filename: str, content: str, append: bool = False) -> str:
        """
        Write document to agent's documentation directory.

        Args:
            filename: Name of the file to write
            content: Content to write
            append: Whether to append or overwrite

        Returns:
            Full path of written file
        """
        filepath = os.path.join(self.doc_dir, filename)
        mode = 'a' if append else 'w'

        with open(filepath, mode) as f:
            if append and os.path.getsize(filepath) > 0:
                f.write('\n\n')
            f.write(content)

        self.outputs.append({
            "type": "document",
            "path": filepath,
            "timestamp": datetime.now().isoformat()
        })

        return filepath

    def read_document(self, filepath: str) -> Optional[str]:
        """
        Read document from specified path.

        Args:
            filepath: Path to document (can be relative to doc_dir)

        Returns:
            Document content or None if not found
        """
        # Try absolute path first
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                return f.read()

        # Try relative to doc directory
        relative_path = os.path.join(self.doc_dir, filepath)
        if os.path.exists(relative_path):
            with open(relative_path, 'r') as f:
                return f.read()

        # Try relative to any doc subdirectory
        doc_root = "doc"
        search_path = os.path.join(doc_root, filepath)
        if os.path.exists(search_path):
            with open(search_path, 'r') as f:
                return f.read()

        return None

    def log_action(self, action: str, details: Dict[str, Any] = None) -> None:
        """
        Log an action performed by the agent.

        Args:
            action: Description of action
            details: Additional details about the action
        """
        log_entry = {
            "agent": self.name,
            "action": action,
            "timestamp": datetime.now().isoformat(),
            "details": details or {}
        }

        # Write to session log
        session_log = f".agent-state/session_logs/{datetime.now().strftime('%Y%m%d')}.jsonl"
        os.makedirs(os.path.dirname(session_log), exist_ok=True)

        with open(session_log, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')

    def get_template(self, template_name: str) -> Optional[str]:
        """
        Get a template from the agent's templates directory.

        Args:
            template_name: Name of template file

        Returns:
            Template content or None if not found
        """
        template_path = f"agents/{self.name}/templates/{template_name}"
        if os.path.exists(template_path):
            with open(template_path, 'r') as f:
                return f.read()
        return None

    def update_context(self, updates: Dict[str, Any]) -> None:
        """
        Update agent's context with new information.

        Args:
            updates: Dictionary of context updates
        """
        self.context.update(updates)
        self.save_state()

    def clear_context(self) -> None:
        """Clear agent's context and outputs."""
        self.context = {}
        self.outputs = []
        self.save_state()

    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary of agent's current state.

        Returns:
            Summary dictionary
        """
        return {
            "agent": self.name,
            "context_keys": list(self.context.keys()),
            "output_count": len(self.outputs),
            "last_output": self.outputs[-1] if self.outputs else None,
            "state_file": self.state_file,
            "doc_dir": self.doc_dir
        }