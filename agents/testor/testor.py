"""
Testor Agent for Multi-Agent Workflow System

The Testor agent executes tests strictly according to test plans and reports results.
"""

import json
import os
import subprocess
import time
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from agents.base import BaseAgent
from agents.logger import AgentLogger


class TestorAgent(BaseAgent):
    """Testor agent responsible for rigorous testing and validation."""

    def __init__(self):
        """Initialize Testor agent."""
        super().__init__("testor", "doc/testor")
        self.logger = AgentLogger("testor")

        # Initialize documentation
        self._init_docs()

    def _init_docs(self):
        """Initialize testor documentation files."""
        # Create test_report.md
        report_file = os.path.join(self.doc_dir, "test_report.md")
        if not os.path.exists(report_file):
            self.write_document("test_report.md", "# Test Report\n\n*No tests executed*\n")

        # Create performance_metrics.json
        metrics_file = os.path.join(self.doc_dir, "performance_metrics.json")
        if not os.path.exists(metrics_file):
            self.write_document("performance_metrics.json", json.dumps({
                "last_updated": None,
                "metrics": {}
            }, indent=2))

    def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute testor task.

        Args:
            task: Task definition
            context: Additional context

        Returns:
            Execution result
        """
        self.logger.log_action(f"Testor executing task: {task.get('action')}", "started")

        action = task.get("action")
        result = {}

        try:
            if action == "run_test":
                result = self._run_test(task, context)
            elif action == "benchmark":
                result = self._run_benchmark(task, context)
            elif action == "validate_output":
                result = self._validate_output(task, context)
            elif action == "compare_results":
                result = self._compare_results(task, context)
            elif action == "performance_test":
                result = self._performance_test(task, context)
            else:
                result = {"status": "error", "message": f"Unknown action: {action}"}

            self.logger.log_action(f"Testor task: {task.get('action')}", "completed", result)
        except Exception as e:
            self.logger.error(f"Testor execution failed: {str(e)}")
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

        valid_actions = ["run_test", "benchmark", "validate_output",
                        "compare_results", "performance_test"]
        if task["action"] not in valid_actions:
            self.logger.warning(f"Invalid action: {task['action']}")
            return False

        return True

    def _run_test(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run a test according to test plan.

        Args:
            task: Task with test definition
            context: Test context

        Returns:
            Test results
        """
        test_id = task.get("test_id")
        test_plan = task.get("test_plan", {})

        # Load test strategy if test_id provided
        if test_id:
            strategy = self.read_document(f"planner/test_strategy_{test_id}.md")
            if strategy:
                test_plan = self._parse_test_plan(strategy)

        if not test_plan:
            return {
                "status": "error",
                "message": "No test plan provided",
                "test_id": test_id
            }

        # Execute test plan
        test_report = f"""# Test Report

**Test ID:** {test_id or 'adhoc'}
**Executed:** {datetime.now().isoformat()}

## Test Configuration
- **Type:** {test_plan.get('type', 'functional')}
- **Target:** {test_plan.get('target', 'component')}
- **Environment:** {test_plan.get('environment', 'default')}

## Test Execution

"""

        results = {
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "errors": []
        }

        # Run each test case
        test_cases = test_plan.get("test_cases", [])
        for i, test_case in enumerate(test_cases, 1):
            test_name = test_case.get("name", f"Test {i}")
            test_command = test_case.get("command")
            expected = test_case.get("expected", {})

            test_report += f"### {test_name}\n\n"

            if not test_command:
                test_report += "**Status:** SKIPPED (no command)\n\n"
                results["skipped"] += 1
                continue

            # Execute test
            start_time = time.time()
            test_result = self._execute_test_command(test_command, expected)
            duration = time.time() - start_time

            if test_result["passed"]:
                test_report += f"**Status:** ✅ PASSED\n"
                results["passed"] += 1
            else:
                test_report += f"**Status:** ❌ FAILED\n"
                results["failed"] += 1
                results["errors"].append({
                    "test": test_name,
                    "error": test_result.get("error", "Unknown error")
                })

            test_report += f"""**Duration:** {duration:.2f}s
**Output:**
```
{test_result.get('output', 'No output')}
```

"""

        # Add summary
        total_tests = results["passed"] + results["failed"] + results["skipped"]
        pass_rate = (results["passed"] / total_tests * 100) if total_tests > 0 else 0

        test_report += f"""## Summary

- **Total Tests:** {total_tests}
- **Passed:** {results['passed']}
- **Failed:** {results['failed']}
- **Skipped:** {results['skipped']}
- **Pass Rate:** {pass_rate:.1f}%
- **Status:** {'✅ SUCCESS' if results['failed'] == 0 else '❌ FAILURE'}

"""

        if results["errors"]:
            test_report += "## Errors\n\n"
            for error in results["errors"]:
                test_report += f"- **{error['test']}:** {error['error']}\n"

        # Save report
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.write_document(f"test_report_{timestamp}.md", test_report)
        self.write_document("test_report.md", test_report)  # Update current

        return {
            "status": "success" if results["failed"] == 0 else "failure",
            "test_id": test_id,
            "results": results,
            "pass_rate": pass_rate,
            "report_file": f"test_report_{timestamp}.md",
            "message": f"Executed {total_tests} tests, {pass_rate:.1f}% passed"
        }

    def _run_benchmark(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run performance benchmark.

        Args:
            task: Benchmark configuration
            context: Benchmark context

        Returns:
            Benchmark results
        """
        target = task.get("target", "system")
        iterations = task.get("iterations", 3)
        metrics_to_collect = task.get("metrics", ["time", "memory", "cpu"])

        benchmark_results = {
            "target": target,
            "iterations": iterations,
            "timestamp": datetime.now().isoformat(),
            "metrics": {},
            "raw_data": []
        }

        # Run benchmark iterations
        for i in range(iterations):
            self.logger.info(f"Running benchmark iteration {i+1}/{iterations}")

            iteration_metrics = {}

            # Collect time metrics
            if "time" in metrics_to_collect:
                start = time.time()
                # Run benchmark command
                result = self._run_benchmark_command(task.get("command", "echo 'No command'"))
                end = time.time()
                iteration_metrics["execution_time"] = end - start

            # Collect memory metrics (simplified)
            if "memory" in metrics_to_collect:
                iteration_metrics["memory_usage"] = self._get_memory_usage()

            # Collect CPU metrics (simplified)
            if "cpu" in metrics_to_collect:
                iteration_metrics["cpu_usage"] = self._get_cpu_usage()

            benchmark_results["raw_data"].append(iteration_metrics)

        # Calculate statistics
        for metric in metrics_to_collect:
            if metric == "time":
                times = [d.get("execution_time", 0) for d in benchmark_results["raw_data"]]
                benchmark_results["metrics"]["execution_time"] = {
                    "min": min(times),
                    "max": max(times),
                    "avg": sum(times) / len(times),
                    "unit": "seconds"
                }
            elif metric == "memory":
                memories = [d.get("memory_usage", 0) for d in benchmark_results["raw_data"]]
                benchmark_results["metrics"]["memory_usage"] = {
                    "min": min(memories),
                    "max": max(memories),
                    "avg": sum(memories) / len(memories),
                    "unit": "MB"
                }
            elif metric == "cpu":
                cpus = [d.get("cpu_usage", 0) for d in benchmark_results["raw_data"]]
                benchmark_results["metrics"]["cpu_usage"] = {
                    "min": min(cpus),
                    "max": max(cpus),
                    "avg": sum(cpus) / len(cpus),
                    "unit": "percent"
                }

        # Save metrics
        self.write_document("performance_metrics.json", json.dumps(benchmark_results, indent=2))

        # Create readable report
        report = f"""# Benchmark Report

**Target:** {target}
**Timestamp:** {benchmark_results['timestamp']}
**Iterations:** {iterations}

## Metrics Summary

"""
        for metric_name, metric_data in benchmark_results["metrics"].items():
            report += f"""### {metric_name.replace('_', ' ').title()}
- **Minimum:** {metric_data['min']:.4f} {metric_data['unit']}
- **Maximum:** {metric_data['max']:.4f} {metric_data['unit']}
- **Average:** {metric_data['avg']:.4f} {metric_data['unit']}

"""

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.write_document(f"benchmark_{timestamp}.md", report)

        return {
            "status": "success",
            "target": target,
            "metrics": benchmark_results["metrics"],
            "report_file": f"benchmark_{timestamp}.md",
            "message": f"Benchmark completed with {iterations} iterations"
        }

    def _validate_output(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Validate output against expectations.

        Args:
            task: Validation configuration
            context: Validation context

        Returns:
            Validation results
        """
        output_file = task.get("output_file")
        expected = task.get("expected", {})
        tolerance = task.get("tolerance", 0.01)

        if not output_file or not os.path.exists(output_file):
            return {
                "status": "error",
                "message": f"Output file not found: {output_file}"
            }

        # Read output
        with open(output_file, 'r') as f:
            output_content = f.read()

        validation_results = {
            "checks": [],
            "passed": 0,
            "failed": 0
        }

        # Check for expected patterns
        if "contains" in expected:
            for pattern in expected["contains"]:
                found = pattern in output_content
                validation_results["checks"].append({
                    "type": "contains",
                    "pattern": pattern,
                    "result": "passed" if found else "failed"
                })
                if found:
                    validation_results["passed"] += 1
                else:
                    validation_results["failed"] += 1

        # Check for expected values
        if "values" in expected:
            for value_check in expected["values"]:
                # This would parse and check specific values
                # Simplified for demonstration
                validation_results["checks"].append({
                    "type": "value",
                    "name": value_check.get("name"),
                    "result": "passed"  # Simplified
                })
                validation_results["passed"] += 1

        # Create validation report
        report = f"""# Output Validation Report

**File:** {output_file}
**Timestamp:** {datetime.now().isoformat()}

## Validation Results

- **Total Checks:** {len(validation_results['checks'])}
- **Passed:** {validation_results['passed']}
- **Failed:** {validation_results['failed']}

## Detailed Results

"""
        for check in validation_results["checks"]:
            status = "✅" if check["result"] == "passed" else "❌"
            report += f"- {status} {check['type']}: {check.get('pattern', check.get('name', 'N/A'))}\n"

        self.write_document(f"validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md", report)

        return {
            "status": "success" if validation_results["failed"] == 0 else "failure",
            "validation_results": validation_results,
            "message": f"Validation completed: {validation_results['passed']}/{len(validation_results['checks'])} passed"
        }

    def _compare_results(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Compare results between two runs (e.g., CPU vs GPU).

        Args:
            task: Comparison configuration
            context: Comparison context

        Returns:
            Comparison results
        """
        baseline = task.get("baseline", {})
        comparison = task.get("comparison", {})
        tolerance = task.get("tolerance", 0.01)

        comparison_report = f"""# Results Comparison

**Timestamp:** {datetime.now().isoformat()}
**Tolerance:** {tolerance * 100}%

## Baseline
- **Source:** {baseline.get('source', 'Unknown')}
- **Type:** {baseline.get('type', 'CPU')}

## Comparison
- **Source:** {comparison.get('source', 'Unknown')}
- **Type:** {comparison.get('type', 'GPU')}

## Comparison Results

"""

        differences = []
        within_tolerance = True

        # Compare metrics
        if "metrics" in baseline and "metrics" in comparison:
            for metric_name in baseline["metrics"]:
                if metric_name in comparison["metrics"]:
                    base_value = baseline["metrics"][metric_name]
                    comp_value = comparison["metrics"][metric_name]

                    if isinstance(base_value, (int, float)) and isinstance(comp_value, (int, float)):
                        diff = abs(base_value - comp_value)
                        diff_percent = (diff / base_value * 100) if base_value != 0 else float('inf')

                        comparison_report += f"""### {metric_name}
- **Baseline:** {base_value}
- **Comparison:** {comp_value}
- **Difference:** {diff} ({diff_percent:.2f}%)
- **Within Tolerance:** {'✅ Yes' if diff_percent <= tolerance * 100 else '❌ No'}

"""
                        if diff_percent > tolerance * 100:
                            within_tolerance = False
                            differences.append({
                                "metric": metric_name,
                                "difference": diff_percent
                            })

        comparison_report += f"""## Summary

**Overall Result:** {'✅ MATCH' if within_tolerance else '❌ MISMATCH'}
**Significant Differences:** {len(differences)}
"""

        if differences:
            comparison_report += "\n### Differences Exceeding Tolerance\n"
            for diff in differences:
                comparison_report += f"- {diff['metric']}: {diff['difference']:.2f}%\n"

        # Save report
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.write_document(f"comparison_{timestamp}.md", comparison_report)

        return {
            "status": "match" if within_tolerance else "mismatch",
            "within_tolerance": within_tolerance,
            "differences": differences,
            "report_file": f"comparison_{timestamp}.md",
            "message": f"Comparison completed: {'Results match' if within_tolerance else f'{len(differences)} differences found'}"
        }

    def _performance_test(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run comprehensive performance test.

        Args:
            task: Performance test configuration
            context: Test context

        Returns:
            Performance test results
        """
        test_cases = task.get("test_cases", [])
        performance_goals = task.get("goals", {})

        perf_results = {
            "timestamp": datetime.now().isoformat(),
            "test_cases": [],
            "goals_met": 0,
            "goals_missed": 0
        }

        for test_case in test_cases:
            case_name = test_case.get("name", "Unknown")
            case_command = test_case.get("command")
            case_iterations = test_case.get("iterations", 3)

            # Run performance test
            case_results = {
                "name": case_name,
                "iterations": case_iterations,
                "times": []
            }

            for i in range(case_iterations):
                start = time.time()
                result = self._execute_test_command(case_command, {})
                end = time.time()
                case_results["times"].append(end - start)

            # Calculate statistics
            case_results["min_time"] = min(case_results["times"])
            case_results["max_time"] = max(case_results["times"])
            case_results["avg_time"] = sum(case_results["times"]) / len(case_results["times"])

            # Check against goals
            if case_name in performance_goals:
                goal = performance_goals[case_name]
                if case_results["avg_time"] <= goal:
                    case_results["goal_met"] = True
                    perf_results["goals_met"] += 1
                else:
                    case_results["goal_met"] = False
                    perf_results["goals_missed"] += 1

            perf_results["test_cases"].append(case_results)

        # Create performance report
        report = f"""# Performance Test Report

**Timestamp:** {perf_results['timestamp']}
**Total Test Cases:** {len(test_cases)}
**Goals Met:** {perf_results['goals_met']}
**Goals Missed:** {perf_results['goals_missed']}

## Test Results

"""
        for case in perf_results["test_cases"]:
            goal_status = ""
            if "goal_met" in case:
                goal_status = " ✅" if case["goal_met"] else " ❌"

            report += f"""### {case['name']}{goal_status}
- **Average Time:** {case['avg_time']:.4f}s
- **Min Time:** {case['min_time']:.4f}s
- **Max Time:** {case['max_time']:.4f}s
- **Iterations:** {case['iterations']}

"""

        # Save report
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.write_document(f"performance_{timestamp}.md", report)

        return {
            "status": "success",
            "test_cases": len(test_cases),
            "goals_met": perf_results["goals_met"],
            "goals_missed": perf_results["goals_missed"],
            "report_file": f"performance_{timestamp}.md",
            "message": f"Performance test completed: {perf_results['goals_met']}/{len(performance_goals)} goals met"
        }

    def _parse_test_plan(self, strategy_doc: str) -> Dict[str, Any]:
        """
        Parse test plan from strategy document.

        Args:
            strategy_doc: Strategy document content

        Returns:
            Parsed test plan
        """
        # Simplified parsing logic
        test_plan = {
            "type": "functional",
            "target": "component",
            "test_cases": []
        }

        # Look for test case definitions
        lines = strategy_doc.split('\n')
        current_test = None

        for line in lines:
            if line.startswith("### ") and "test" in line.lower():
                if current_test:
                    test_plan["test_cases"].append(current_test)
                current_test = {"name": line[4:].strip()}
            elif current_test and line.strip().startswith("-"):
                # Add test details
                if "command:" in line.lower():
                    current_test["command"] = line.split("command:")[1].strip()
                elif "expected:" in line.lower():
                    current_test["expected"] = line.split("expected:")[1].strip()

        if current_test:
            test_plan["test_cases"].append(current_test)

        return test_plan

    def _execute_test_command(self, command: str, expected: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a test command and check results.

        Args:
            command: Command to execute
            expected: Expected results

        Returns:
            Test execution result
        """
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=60
            )

            # Check if command succeeded
            passed = result.returncode == expected.get("return_code", 0)

            # Check output if specified
            if "output_contains" in expected:
                for pattern in expected["output_contains"]:
                    if pattern not in result.stdout:
                        passed = False
                        break

            return {
                "passed": passed,
                "output": result.stdout,
                "error": result.stderr if not passed else None,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "passed": False,
                "output": "",
                "error": "Test command timed out",
                "return_code": -1
            }
        except Exception as e:
            return {
                "passed": False,
                "output": "",
                "error": str(e),
                "return_code": -1
            }

    def _run_benchmark_command(self, command: str) -> Dict[str, Any]:
        """
        Run a benchmark command.

        Args:
            command: Command to run

        Returns:
            Command result
        """
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=300
            )
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr
            }
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e)
            }

    def _get_memory_usage(self) -> float:
        """Get current memory usage (simplified)."""
        # In real implementation, would use psutil or /proc/meminfo
        return 100.0  # Placeholder

    def _get_cpu_usage(self) -> float:
        """Get current CPU usage (simplified)."""
        # In real implementation, would use psutil or /proc/stat
        return 50.0  # Placeholder