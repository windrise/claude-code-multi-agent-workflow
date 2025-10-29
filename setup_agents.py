#!/usr/bin/env python3
"""
Setup script for Multi-Agent Workflow System

Initializes the system and creates necessary directories and files.
"""

import os
import sys
import json
from pathlib import Path


def setup():
    """Setup the multi-agent workflow system."""
    print("Setting up Multi-Agent Workflow System...")

    # Create necessary directories
    directories = [
        ".claude/commands",
        ".agent-state/session_logs",
        "agents/manager/templates",
        "agents/planner/templates",
        "agents/actor/templates",
        "agents/testor/templates",
        "doc/manager",
        "doc/planner",
        "doc/actor",
        "doc/testor"
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")

    # Create initial configuration
    config = {
        "version": "1.0.0",
        "project": {
            "name": "OpenFOAM GPU Acceleration",
            "type": "cuda_development",
            "docker": {
                "container": "openfoam10",
                "image": "openfoam10-cuda",
                "service": "openfoam10"
            }
        },
        "agents": {
            "manager": {
                "enabled": True,
                "auto_decompose": True,
                "max_subtasks": 10
            },
            "planner": {
                "enabled": True,
                "optimization_enabled": True,
                "default_effort_unit": "hours"
            },
            "actor": {
                "enabled": True,
                "safe_mode": True,
                "require_validation": True
            },
            "testor": {
                "enabled": True,
                "default_iterations": 3,
                "performance_tracking": True
            }
        },
        "workflow": {
            "auto_save": True,
            "state_persistence": True,
            "logging_level": "INFO"
        }
    }

    config_file = ".claude/config.json"
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)
    print(f"✓ Created configuration: {config_file}")

    # Create .gitignore for agent state
    gitignore_content = """# Agent state files
.agent-state/
*.log
*.pyc
__pycache__/
.DS_Store
"""

    with open(".agent-state/.gitignore", 'w') as f:
        f.write(gitignore_content)
    print("✓ Created .gitignore for state files")

    # Check Python dependencies
    print("\nChecking dependencies...")
    required_modules = ["json", "datetime", "subprocess", "argparse"]
    missing = []

    for module in required_modules:
        try:
            __import__(module)
            print(f"✓ {module} available")
        except ImportError:
            missing.append(module)
            print(f"✗ {module} missing")

    if missing:
        print(f"\nWarning: Missing modules: {', '.join(missing)}")
    else:
        print("\n✓ All dependencies satisfied")

    # Test agent imports
    print("\nTesting agent modules...")
    try:
        from agents.manager import ManagerAgent
        print("✓ Manager agent imported successfully")
        from agents.planner import PlannerAgent
        print("✓ Planner agent imported successfully")
        from agents.actor import ActorAgent
        print("✓ Actor agent imported successfully")
        from agents.testor import TestorAgent
        print("✓ Testor agent imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import agents: {e}")
        return False

    print("\n✅ Setup completed successfully!")
    print("\nQuick Start:")
    print("1. Interactive mode: python orchestrator.py --interactive")
    print("2. Start workflow: python orchestrator.py --workflow 'Your task description'")
    print("3. Check status: python orchestrator.py --status")
    print("\nOr use slash commands in Claude Code:")
    print('  /manager "Continue GPU optimization work"')

    return True


def reset():
    """Reset the system state."""
    print("Resetting system state...")

    # Clear state files
    state_files = [
        ".agent-state/current_workflow.json",
        ".agent-state/task_queue.json",
        ".agent-state/metrics.json"
    ]

    for file in state_files:
        if os.path.exists(file):
            os.remove(file)
            print(f"✓ Removed {file}")

    # Clear agent documents
    doc_dirs = ["doc/manager", "doc/planner", "doc/actor", "doc/testor"]
    for doc_dir in doc_dirs:
        if os.path.exists(doc_dir):
            for file in os.listdir(doc_dir):
                file_path = os.path.join(doc_dir, file)
                if os.path.isfile(file_path):
                    os.remove(file_path)
            print(f"✓ Cleared {doc_dir}")

    print("✅ System reset completed")


def test():
    """Run a simple test of the system."""
    print("Running system test...")

    try:
        from orchestrator import WorkflowOrchestrator

        orchestrator = WorkflowOrchestrator()
        print("✓ Orchestrator initialized")

        # Test status command
        status = orchestrator.get_status()
        print(f"✓ Status retrieved: {status['metrics']['total_workflows']} workflows")

        # Test command routing
        result = orchestrator.process_command("/system status")
        if result.get("status") == "error" and "Unknown agent: system" in result.get("message", ""):
            print("✓ Command routing works (expected error for system agent)")
        else:
            print(f"✓ Command processed: {result.get('status')}")

        print("\n✅ System test passed!")
        return True

    except Exception as e:
        print(f"✗ System test failed: {e}")
        return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Setup Multi-Agent Workflow System")
    parser.add_argument("--reset", action="store_true", help="Reset system state")
    parser.add_argument("--test", action="store_true", help="Run system test")

    args = parser.parse_args()

    if args.reset:
        reset()
    elif args.test:
        test()
    else:
        setup()