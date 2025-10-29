#!/usr/bin/env python3
"""
Example workflow demonstration for the Multi-Agent System

This script demonstrates a complete workflow for GPU acceleration.
"""

import json
import time
from orchestrator import WorkflowOrchestrator


def demonstrate_workflow():
    """Demonstrate a complete multi-agent workflow."""
    print("=" * 60)
    print("Multi-Agent Workflow System - Demonstration")
    print("=" * 60)
    print()

    # Initialize orchestrator
    orchestrator = WorkflowOrchestrator()
    print("✓ Orchestrator initialized")
    print()

    # Step 1: Start a new workflow
    print("Step 1: Starting new workflow...")
    print("-" * 40)
    workflow_result = orchestrator.start_workflow(
        "Implement GPU acceleration for OpenFOAM k-epsilon model",
        priority="high",
        category="gpu_acceleration"
    )
    print(f"Workflow ID: {workflow_result.get('workflow_id')}")
    print(f"Status: {workflow_result.get('status')}")
    print()

    # Step 2: Create implementation plan
    print("Step 2: Creating implementation plan...")
    print("-" * 40)
    plan_command = '/planner create-plan "GPU k-epsilon implementation"'
    plan_result = orchestrator.process_command(plan_command)
    plan_id = plan_result.get('plan_id', 'unknown')
    print(f"Plan ID: {plan_id}")
    print(f"Steps: {plan_result.get('total_steps', 0)}")
    print()

    # Step 3: Create test strategy
    print("Step 3: Creating test strategy...")
    print("-" * 40)
    test_command = '/planner test-strategy "GPU k-epsilon model"'
    test_result = orchestrator.process_command(test_command)
    print(f"Test Strategy: {test_result.get('strategy_id')}")
    print(f"Test Types: {', '.join(test_result.get('test_types', []))}")
    print()

    # Step 4: Validate execution plan
    print("Step 4: Validating execution plan...")
    print("-" * 40)
    validate_command = f'/actor validate {plan_id}'
    validate_result = orchestrator.process_command(validate_command)
    print(f"Validation: {validate_result.get('status')}")
    print(f"Executable: {validate_result.get('executable', False)}")
    print()

    # Step 5: Check workflow status
    print("Step 5: Checking workflow status...")
    print("-" * 40)
    status = orchestrator.get_status()
    print(f"Current Workflow: {status['current_workflow']['id']}")
    print(f"Task Queue: {status['task_queue']['total']} total")
    print(f"  - Pending: {status['task_queue']['pending']}")
    print(f"  - In Progress: {status['task_queue']['in_progress']}")
    print(f"  - Completed: {status['task_queue']['completed']}")
    print()

    # Step 6: Demonstrate task assignment
    print("Step 6: Task assignment demonstration...")
    print("-" * 40)

    # Add a sample task
    orchestrator.state_manager.add_task({
        "type": "implementation",
        "description": "Implement CUDA kernel for k-epsilon",
        "assigned_to": None
    })

    # Get the task ID (it would be the last added task)
    pending_tasks = orchestrator.state_manager.get_pending_tasks()
    if pending_tasks:
        task_id = pending_tasks[-1]['id']
        assign_command = f'/manager assign {task_id} to actor'
        assign_result = orchestrator.process_command(assign_command)
        print(f"Task {task_id} assigned to: {assign_result.get('assigned_to')}")
    print()

    # Step 7: Generate progress report
    print("Step 7: Generating progress report...")
    print("-" * 40)
    progress_command = '/manager check_progress'
    progress_result = orchestrator.process_command(progress_command)
    print(f"Progress report generated: {progress_result.get('status')}")
    print()

    # Step 8: Demonstrate benchmark command
    print("Step 8: Running performance benchmark...")
    print("-" * 40)
    benchmark_command = '/testor benchmark "gpu_matrix_operations"'
    benchmark_result = orchestrator.process_command(benchmark_command)
    print(f"Benchmark status: {benchmark_result.get('status')}")
    if 'metrics' in benchmark_result:
        for metric, data in benchmark_result['metrics'].items():
            print(f"  {metric}: {data.get('avg', 0):.4f} {data.get('unit', '')}")
    print()

    # Final summary
    print("=" * 60)
    print("Workflow Demonstration Complete")
    print("=" * 60)
    print()
    print("Generated Documentation:")
    print("  - doc/manager/todos.md - Manager TODO list")
    print("  - doc/manager/workflow_status.json - Workflow status")
    print("  - doc/planner/current_plan.md - Implementation plan")
    print("  - doc/planner/test_strategy.md - Test strategy")
    print("  - doc/actor/execution_details.md - Execution log")
    print("  - doc/testor/test_report.md - Test results")
    print()
    print("Next Steps:")
    print("  1. Review generated plans in doc/planner/")
    print("  2. Execute implementation with /actor execute")
    print("  3. Run tests with /testor run")
    print("  4. Check progress with /manager status")


def interactive_demo():
    """Run an interactive demonstration."""
    print("=" * 60)
    print("Multi-Agent Workflow System - Interactive Demo")
    print("=" * 60)
    print()
    print("This demo will guide you through using the multi-agent system.")
    print()

    orchestrator = WorkflowOrchestrator()

    while True:
        print("\nChoose an action:")
        print("1. Start new workflow")
        print("2. Create implementation plan")
        print("3. Execute plan")
        print("4. Run tests")
        print("5. Check status")
        print("6. View help")
        print("0. Exit")

        choice = input("\nEnter choice (0-6): ").strip()

        if choice == "0":
            print("Exiting demo...")
            break
        elif choice == "1":
            description = input("Enter workflow description: ").strip()
            if description:
                result = orchestrator.start_workflow(description)
                print(json.dumps(result, indent=2))
        elif choice == "2":
            description = input("Enter plan description: ").strip()
            if description:
                command = f'/planner create-plan "{description}"'
                result = orchestrator.process_command(command)
                print(json.dumps(result, indent=2))
        elif choice == "3":
            plan_id = input("Enter plan ID to execute: ").strip()
            if plan_id:
                command = f'/actor execute {plan_id}'
                result = orchestrator.process_command(command)
                print(json.dumps(result, indent=2))
        elif choice == "4":
            test_id = input("Enter test ID to run: ").strip()
            if test_id:
                command = f'/testor run {test_id}'
                result = orchestrator.process_command(command)
                print(json.dumps(result, indent=2))
        elif choice == "5":
            status = orchestrator.get_status()
            print(json.dumps(status, indent=2))
        elif choice == "6":
            help_text = orchestrator.command_router.format_command_help()
            print(help_text)
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Multi-Agent Workflow Demonstration")
    parser.add_argument("--interactive", action="store_true",
                       help="Run interactive demonstration")
    parser.add_argument("--auto", action="store_true",
                       help="Run automated demonstration")

    args = parser.parse_args()

    if args.interactive:
        interactive_demo()
    elif args.auto:
        demonstrate_workflow()
    else:
        # Default to automated demo
        demonstrate_workflow()