"""
Logger for Multi-Agent Workflow System

Provides unified logging for all agents.
"""

import os
import json
from datetime import datetime
from typing import Any, Dict, Optional
from enum import Enum


class LogLevel(Enum):
    """Log level enumeration."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class AgentLogger:
    """Unified logger for multi-agent system."""

    def __init__(self, agent_name: str = "system", log_dir: str = ".agent-state/session_logs"):
        """
        Initialize logger.

        Args:
            agent_name: Name of the agent using this logger
            log_dir: Directory for log files
        """
        self.agent_name = agent_name
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)

        # Create daily log file
        self.log_file = os.path.join(
            log_dir,
            f"{datetime.now().strftime('%Y%m%d')}.jsonl"
        )

    def log(self, level: LogLevel, message: str, details: Dict[str, Any] = None) -> None:
        """
        Log a message.

        Args:
            level: Log level
            message: Log message
            details: Additional details
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.agent_name,
            "level": level.value,
            "message": message,
            "details": details or {}
        }

        # Write to log file
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')

        # Also print to console for immediate feedback
        if level in [LogLevel.ERROR, LogLevel.CRITICAL]:
            print(f"[{level.value}] {self.agent_name}: {message}")
        elif level == LogLevel.WARNING:
            print(f"[WARNING] {self.agent_name}: {message}")

    def debug(self, message: str, details: Dict[str, Any] = None) -> None:
        """Log debug message."""
        self.log(LogLevel.DEBUG, message, details)

    def info(self, message: str, details: Dict[str, Any] = None) -> None:
        """Log info message."""
        self.log(LogLevel.INFO, message, details)

    def warning(self, message: str, details: Dict[str, Any] = None) -> None:
        """Log warning message."""
        self.log(LogLevel.WARNING, message, details)

    def error(self, message: str, details: Dict[str, Any] = None) -> None:
        """Log error message."""
        self.log(LogLevel.ERROR, message, details)

    def critical(self, message: str, details: Dict[str, Any] = None) -> None:
        """Log critical message."""
        self.log(LogLevel.CRITICAL, message, details)

    def log_action(self, action: str, status: str = "started", details: Dict[str, Any] = None) -> None:
        """
        Log an action with status.

        Args:
            action: Action description
            status: Action status (started, completed, failed)
            details: Additional details
        """
        message = f"Action '{action}' {status}"
        action_details = {"action": action, "status": status}
        if details:
            action_details.update(details)
        self.info(message, action_details)

    def log_task_execution(self, task_id: str, phase: str, details: Dict[str, Any] = None) -> None:
        """
        Log task execution phase.

        Args:
            task_id: Task identifier
            phase: Execution phase
            details: Additional details
        """
        message = f"Task {task_id}: {phase}"
        task_details = {"task_id": task_id, "phase": phase}
        if details:
            task_details.update(details)
        self.info(message, task_details)

    def get_recent_logs(self, count: int = 50, level_filter: Optional[LogLevel] = None) -> list:
        """
        Get recent log entries.

        Args:
            count: Number of entries to retrieve
            level_filter: Filter by log level

        Returns:
            List of log entries
        """
        entries = []

        if os.path.exists(self.log_file):
            with open(self.log_file, 'r') as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        if not level_filter or entry.get("level") == level_filter.value:
                            entries.append(entry)
                    except json.JSONDecodeError:
                        continue

        # Return most recent entries
        return entries[-count:] if len(entries) > count else entries

    def create_session_marker(self, session_type: str = "workflow") -> str:
        """
        Create a session marker in logs.

        Args:
            session_type: Type of session

        Returns:
            Session ID
        """
        session_id = f"{session_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.info(f"=== SESSION START: {session_id} ===", {"session_id": session_id, "type": session_type})
        return session_id

    def close_session_marker(self, session_id: str) -> None:
        """
        Close a session marker.

        Args:
            session_id: Session identifier
        """
        self.info(f"=== SESSION END: {session_id} ===", {"session_id": session_id})