#!/usr/bin/env python3
"""
Multi-Agent Workflow System Orchestrator

Main entry point for the multi-agent system.
"""

import sys
import os
import json
import argparse
from datetime import datetime
from typing import Dict, Any, List, Optional

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.manager import ManagerAgent
from agents.planner import PlannerAgent
from agents.actor import ActorAgent
from agents.testor import TestorAgent
from agents.state_manager import StateManager
from agents.command_router import CommandRouter
from agents.logger import AgentLogger


class WorkflowOrchestrator:
    """Main orchestrator for the multi-agent workflow system."""

    def __init__(self):
        """Initialize the orchestrator."""
        self.agents = {
            "manager": ManagerAgent(),
            "planner": PlannerAgent(),
            "actor": ActorAgent(),
            "testor": TestorAgent()
        }
        self.state_manager = StateManager()
        self.command_router = CommandRouter()
        self.logger = AgentLogger("orchestrator")

    def process_command(self, command_text: str) -> Dict[str, Any]:
        """
        Process a slash command.

        Args:
            command_text: The command text to process

        Returns:
            Command execution result
        """
        self.logger.info(f"Processing command: {command_text}")

        # Parse command
        parsed = self.command_router.parse_command(command_text)
        if not parsed:
            return {
                "status": "error",
                "message": f"Invalid command: {command_text}",
                "help": "Use /help for available commands"
            }

        # Route to appropriate agent
        agent_name = parsed.get("agent")
        if agent_name not in self.agents:
            return {
                "status": "error",
                "message": f"Unknown agent: {agent_name}"
            }

        agent = self.agents[agent_name]

        # Execute command
        task = {k: v for k, v in parsed.items() if k not in ["agent", "timestamp"]}
        result = agent.execute(task)

        # Log result
        self.logger.info(f"Command completed: {result.get('status')}")

        return result

    def start_workflow(self, description: str, **kwargs) -> Dict[str, Any]:
        """
        Start a new workflow.

        Args:
            description: Workflow description
            **kwargs: Additional workflow parameters

        Returns:
            Workflow initialization result
        """
        command = f'/manager start-workflow "{description}"'
        for key, value in kwargs.items():
            command += f" {key}={value}"

        return self.process_command(command)

    def get_status(self) -> Dict[str, Any]:
        """
        Get system status.

        Returns:
            System status information
        """
        status = self.state_manager.get_summary()

        # Add agent status
        status["agents"] = {}
        for name, agent in self.agents.items():
            status["agents"][name] = agent.get_summary()

        return status

    def execute_plan(self, plan_id: str) -> Dict[str, Any]:
        """
        Execute a complete workflow plan.

        Args:
            plan_id: Plan identifier

        Returns:
            Execution result
        """
        results = []

        # 1. Validate plan with Actor
        validate_result = self.process_command(f"/actor validate {plan_id}")
        results.append(("validation", validate_result))

        if validate_result.get("status") != "validated":
            return {
                "status": "error",
                "message": "Plan validation failed",
                "results": results
            }

        # 2. Execute with Actor
        execute_result = self.process_command(f"/actor execute {plan_id}")
        results.append(("execution", execute_result))

        if execute_result.get("status") not in ["success", "partial"]:
            return {
                "status": "error",
                "message": "Execution failed",
                "results": results
            }

        # 3. Test with Testor
        test_result = self.process_command(f"/testor run {plan_id}")
        results.append(("testing", test_result))

        return {
            "status": "success" if test_result.get("status") == "success" else "partial",
            "plan_id": plan_id,
            "results": results,
            "message": "Workflow execution completed"
        }


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Multi-Agent Workflow System")
    parser.add_argument("command", nargs="?", help="Command to execute")
    parser.add_argument("--status", action="store_true", help="Show system status")
    parser.add_argument("--workflow", help="Start a new workflow")
    parser.add_argument("--execute", help="Execute a plan")
    parser.add_argument("--interactive", action="store_true", help="Interactive mode")

    args = parser.parse_args()

    orchestrator = WorkflowOrchestrator()

    if args.status:
        status = orchestrator.get_status()
        print(json.dumps(status, indent=2))
    elif args.workflow:
        result = orchestrator.start_workflow(args.workflow)
        print(json.dumps(result, indent=2))
    elif args.execute:
        result = orchestrator.execute_plan(args.execute)
        print(json.dumps(result, indent=2))
    elif args.command:
        result = orchestrator.process_command(args.command)
        print(json.dumps(result, indent=2))
    elif args.interactive:
        print("Multi-Agent Workflow System - Interactive Mode")
        print("Type 'help' for available commands, 'quit' to exit")
        print()

        while True:
            try:
                command = input(">>> ").strip()
                if command.lower() in ["quit", "exit"]:
                    break
                elif command.lower() == "help":
                    print(orchestrator.command_router.format_command_help())
                elif command:
                    result = orchestrator.process_command(command)
                    print(json.dumps(result, indent=2))
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()