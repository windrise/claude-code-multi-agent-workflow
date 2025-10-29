"""
Command Router for Multi-Agent Workflow System

Routes commands to appropriate agents based on patterns.
"""

import re
import json
from typing import Dict, Any, Callable, Optional, Tuple, List
from datetime import datetime


class CommandRouter:
    """Routes commands to appropriate agents."""

    def __init__(self):
        """Initialize command router."""
        self.commands = {}
        self.patterns = []
        self._register_default_commands()

    def _register_default_commands(self):
        """Register default command patterns."""
        # Manager commands
        self.register_pattern(
            r'^/manager\s+start-workflow\s+"([^"]+)"(?:\s+(\w+)=(\S+))*',
            self._parse_manager_start
        )
        self.register_pattern(
            r'^/manager\s+status',
            self._parse_manager_status
        )
        self.register_pattern(
            r'^/manager\s+assign\s+(\w+)\s+to\s+(\w+)',
            self._parse_manager_assign
        )

        # Planner commands
        self.register_pattern(
            r'^/planner\s+create-plan\s+"([^"]+)"',
            self._parse_planner_create
        )
        self.register_pattern(
            r'^/planner\s+optimize-plan\s+(\S+)',
            self._parse_planner_optimize
        )
        self.register_pattern(
            r'^/planner\s+test-strategy\s+"([^"]+)"',
            self._parse_planner_test
        )

        # Actor commands
        self.register_pattern(
            r'^/actor\s+execute\s+(\S+)',
            self._parse_actor_execute
        )
        self.register_pattern(
            r'^/actor\s+validate\s+(\S+)',
            self._parse_actor_validate
        )

        # Testor commands
        self.register_pattern(
            r'^/testor\s+run\s+(\S+)',
            self._parse_testor_run
        )
        self.register_pattern(
            r'^/testor\s+benchmark\s+(\S+)',
            self._parse_testor_benchmark
        )

        # System commands
        self.register_pattern(
            r'^/system\s+status',
            self._parse_system_status
        )
        self.register_pattern(
            r'^/system\s+clear-tasks',
            self._parse_system_clear
        )

    def register_pattern(self, pattern: str, parser: Callable) -> None:
        """
        Register a command pattern.

        Args:
            pattern: Regex pattern to match
            parser: Function to parse matched command
        """
        self.patterns.append((re.compile(pattern), parser))

    def register_command(self, command: str, handler: Callable) -> None:
        """
        Register a simple command.

        Args:
            command: Command string
            handler: Handler function
        """
        self.commands[command] = handler

    def parse_command(self, command_text: str) -> Optional[Dict[str, Any]]:
        """
        Parse a command string.

        Args:
            command_text: Command text to parse

        Returns:
            Parsed command dictionary or None
        """
        # Remove leading/trailing whitespace
        command_text = command_text.strip()

        # Check simple commands first
        for cmd, handler in self.commands.items():
            if command_text.startswith(cmd):
                return handler(command_text)

        # Check patterns
        for pattern, parser in self.patterns:
            match = pattern.match(command_text)
            if match:
                return parser(match)

        return None

    def _parse_manager_start(self, match) -> Dict[str, Any]:
        """Parse manager start-workflow command."""
        task = match.group(1)
        params = {}

        # Extract additional parameters
        full_text = match.group(0)
        param_pattern = r'(\w+)=(\S+)'
        for param_match in re.finditer(param_pattern, full_text):
            key = param_match.group(1)
            value = param_match.group(2)
            # Try to parse as JSON for complex values
            try:
                value = json.loads(value)
            except:
                pass
            params[key] = value

        return {
            "agent": "manager",
            "action": "start_workflow",
            "task": task,
            "parameters": params,
            "timestamp": datetime.now().isoformat()
        }

    def _parse_manager_status(self, match) -> Dict[str, Any]:
        """Parse manager status command."""
        return {
            "agent": "manager",
            "action": "status",
            "timestamp": datetime.now().isoformat()
        }

    def _parse_manager_assign(self, match) -> Dict[str, Any]:
        """Parse manager assign command."""
        task_id = match.group(1)
        agent = match.group(2)
        return {
            "agent": "manager",
            "action": "assign",
            "task_id": task_id,
            "assign_to": agent,
            "timestamp": datetime.now().isoformat()
        }

    def _parse_planner_create(self, match) -> Dict[str, Any]:
        """Parse planner create-plan command."""
        description = match.group(1)
        return {
            "agent": "planner",
            "action": "create_plan",
            "description": description,
            "timestamp": datetime.now().isoformat()
        }

    def _parse_planner_optimize(self, match) -> Dict[str, Any]:
        """Parse planner optimize-plan command."""
        plan_id = match.group(1)
        return {
            "agent": "planner",
            "action": "optimize_plan",
            "plan_id": plan_id,
            "timestamp": datetime.now().isoformat()
        }

    def _parse_planner_test(self, match) -> Dict[str, Any]:
        """Parse planner test-strategy command."""
        target = match.group(1)
        return {
            "agent": "planner",
            "action": "create_test_strategy",
            "target": target,
            "timestamp": datetime.now().isoformat()
        }

    def _parse_actor_execute(self, match) -> Dict[str, Any]:
        """Parse actor execute command."""
        task_id = match.group(1)
        return {
            "agent": "actor",
            "action": "execute",
            "task_id": task_id,
            "timestamp": datetime.now().isoformat()
        }

    def _parse_actor_validate(self, match) -> Dict[str, Any]:
        """Parse actor validate command."""
        task_id = match.group(1)
        return {
            "agent": "actor",
            "action": "validate",
            "task_id": task_id,
            "timestamp": datetime.now().isoformat()
        }

    def _parse_testor_run(self, match) -> Dict[str, Any]:
        """Parse testor run command."""
        test_id = match.group(1)
        return {
            "agent": "testor",
            "action": "run_test",
            "test_id": test_id,
            "timestamp": datetime.now().isoformat()
        }

    def _parse_testor_benchmark(self, match) -> Dict[str, Any]:
        """Parse testor benchmark command."""
        target = match.group(1)
        return {
            "agent": "testor",
            "action": "benchmark",
            "target": target,
            "timestamp": datetime.now().isoformat()
        }

    def _parse_system_status(self, match) -> Dict[str, Any]:
        """Parse system status command."""
        return {
            "agent": "system",
            "action": "status",
            "timestamp": datetime.now().isoformat()
        }

    def _parse_system_clear(self, match) -> Dict[str, Any]:
        """Parse system clear-tasks command."""
        return {
            "agent": "system",
            "action": "clear_tasks",
            "timestamp": datetime.now().isoformat()
        }

    def extract_parameters(self, text: str) -> Dict[str, Any]:
        """
        Extract key=value parameters from text.

        Args:
            text: Text containing parameters

        Returns:
            Dictionary of extracted parameters
        """
        params = {}
        # Pattern for key=value or key="value with spaces"
        pattern = r'(\w+)=(?:"([^"]+)"|(\S+))'

        for match in re.finditer(pattern, text):
            key = match.group(1)
            # Get quoted value or unquoted value
            value = match.group(2) if match.group(2) else match.group(3)

            # Try to parse as JSON for complex values
            try:
                value = json.loads(value)
            except:
                # Try to convert to appropriate type
                if value.lower() == 'true':
                    value = True
                elif value.lower() == 'false':
                    value = False
                elif value.isdigit():
                    value = int(value)
                elif value.replace('.', '').isdigit():
                    value = float(value)

            params[key] = value

        return params

    def format_command_help(self) -> str:
        """
        Generate help text for available commands.

        Returns:
            Formatted help text
        """
        help_text = """# Multi-Agent Workflow System Commands

## Manager Commands
- `/manager start-workflow "description" [priority=high] [category=gpu]` - Start a new workflow
- `/manager status` - Show workflow status
- `/manager assign <task_id> to <agent>` - Assign task to specific agent

## Planner Commands
- `/planner create-plan "description"` - Create implementation plan
- `/planner optimize-plan <plan_id>` - Optimize existing plan
- `/planner test-strategy "target"` - Create test strategy

## Actor Commands
- `/actor execute <task_id>` - Execute specified task
- `/actor validate <task_id>` - Validate task before execution

## Testor Commands
- `/testor run <test_id>` - Run specified test
- `/testor benchmark <target>` - Run performance benchmark

## System Commands
- `/system status` - Show system status
- `/system clear-tasks` - Clear completed tasks from queue

## Parameter Formats
- Simple: `key=value`
- String with spaces: `key="value with spaces"`
- Boolean: `key=true` or `key=false`
- Number: `key=123` or `key=12.34`
- JSON: `key={"nested": "object"}`
"""
        return help_text

    def get_command_suggestions(self, partial: str) -> List[str]:
        """
        Get command suggestions based on partial input.

        Args:
            partial: Partial command text

        Returns:
            List of suggested commands
        """
        suggestions = []
        patterns_text = [
            "/manager start-workflow",
            "/manager status",
            "/manager assign",
            "/planner create-plan",
            "/planner optimize-plan",
            "/planner test-strategy",
            "/actor execute",
            "/actor validate",
            "/testor run",
            "/testor benchmark",
            "/system status",
            "/system clear-tasks"
        ]

        for pattern in patterns_text:
            if pattern.startswith(partial):
                suggestions.append(pattern)

        return suggestions