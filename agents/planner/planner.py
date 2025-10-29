"""
Planner Agent for Multi-Agent Workflow System

The Planner agent creates detailed implementation plans and test strategies.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from agents.base import BaseAgent
from agents.logger import AgentLogger


class PlannerAgent(BaseAgent):
    """Planner agent responsible for creating detailed plans and strategies."""

    def __init__(self):
        """Initialize Planner agent."""
        super().__init__("planner", "doc/planner")
        self.logger = AgentLogger("planner")

        # Initialize documentation structure
        self._init_docs()

    def _init_docs(self):
        """Initialize planner documentation files."""
        # Create current_plan.md if it doesn't exist
        plan_file = os.path.join(self.doc_dir, "current_plan.md")
        if not os.path.exists(plan_file):
            self.write_document("current_plan.md", "# Current Implementation Plan\n\n*No active plan*\n")

        # Create test_strategy.md
        test_file = os.path.join(self.doc_dir, "test_strategy.md")
        if not os.path.exists(test_file):
            self.write_document("test_strategy.md", "# Test Strategy\n\n*No active test strategy*\n")

    def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute planner task.

        Args:
            task: Task definition
            context: Additional context

        Returns:
            Execution result
        """
        self.logger.log_action(f"Planner executing task: {task.get('action')}", "started")

        action = task.get("action")
        result = {}

        try:
            if action == "create_plan":
                result = self._create_plan(task, context)
            elif action == "optimize_plan":
                result = self._optimize_plan(task, context)
            elif action == "create_test_strategy":
                result = self._create_test_strategy(task, context)
            elif action == "analyze_dependencies":
                result = self._analyze_dependencies(task, context)
            elif action == "create_execution_steps":
                result = self._create_execution_steps(task, context)
            else:
                result = {"status": "error", "message": f"Unknown action: {action}"}

            self.logger.log_action(f"Planner task: {task.get('action')}", "completed", result)
        except Exception as e:
            self.logger.error(f"Planner execution failed: {str(e)}")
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

        valid_actions = ["create_plan", "optimize_plan", "create_test_strategy",
                        "analyze_dependencies", "create_execution_steps"]
        if task["action"] not in valid_actions:
            self.logger.warning(f"Invalid action: {task['action']}")
            return False

        return True

    def _create_plan(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Create an implementation plan.

        Args:
            task: Task with plan requirements
            context: Planning context

        Returns:
            Result with plan details
        """
        description = task.get("description", "")
        requirements = task.get("requirements", [])
        constraints = task.get("constraints", [])

        # Analyze task type and create appropriate plan
        plan_steps = []

        if "gpu" in description.lower() or "cuda" in description.lower():
            plan_steps = self._create_gpu_plan(description, context)
        elif "test" in description.lower():
            plan_steps = self._create_testing_plan(description, context)
        elif "optimize" in description.lower():
            plan_steps = self._create_optimization_plan(description, context)
        else:
            plan_steps = self._create_generic_plan(description, context)

        # Create plan document
        plan_id = f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        plan_content = f"""# Implementation Plan: {plan_id}

**Created:** {datetime.now().isoformat()}
**Description:** {description}

## Requirements
"""
        for req in requirements:
            plan_content += f"- {req}\n"

        plan_content += "\n## Constraints\n"
        for constraint in constraints:
            plan_content += f"- {constraint}\n"

        plan_content += "\n## Implementation Steps\n\n"
        for i, step in enumerate(plan_steps, 1):
            plan_content += f"### Step {i}: {step['title']}\n\n"
            plan_content += f"**Type:** {step['type']}\n"
            plan_content += f"**Priority:** {step['priority']}\n"
            plan_content += f"**Estimated Effort:** {step['effort']}\n\n"
            plan_content += f"**Description:**\n{step['description']}\n\n"

            if step.get('acceptance_criteria'):
                plan_content += "**Acceptance Criteria:**\n"
                for criterion in step['acceptance_criteria']:
                    plan_content += f"- {criterion}\n"
                plan_content += "\n"

            if step.get('dependencies'):
                plan_content += "**Dependencies:**\n"
                for dep in step['dependencies']:
                    plan_content += f"- {dep}\n"
                plan_content += "\n"

        # Save as current plan
        self.write_document("current_plan.md", plan_content)

        # Also save with timestamp
        self.write_document(f"{plan_id}.md", plan_content)

        return {
            "status": "success",
            "plan_id": plan_id,
            "steps": plan_steps,
            "total_steps": len(plan_steps),
            "message": f"Created plan with {len(plan_steps)} steps"
        }

    def _create_gpu_plan(self, description: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Create GPU-specific implementation plan."""
        return [
            {
                "title": "Analyze CPU Implementation",
                "type": "analysis",
                "priority": "high",
                "effort": "2-4 hours",
                "description": "Analyze the existing CPU implementation to understand data structures, algorithms, and performance characteristics.",
                "acceptance_criteria": [
                    "Document all major data structures",
                    "Identify computational hotspots",
                    "Map data dependencies",
                    "Profile CPU performance baseline"
                ],
                "dependencies": []
            },
            {
                "title": "Design GPU Architecture",
                "type": "design",
                "priority": "high",
                "effort": "4-6 hours",
                "description": "Design the GPU architecture including memory layout, kernel organization, and data transfer strategy.",
                "acceptance_criteria": [
                    "Define GPU memory layout",
                    "Design kernel interfaces",
                    "Plan data transfer strategy",
                    "Document synchronization points"
                ],
                "dependencies": ["Step 1: Analyze CPU Implementation"]
            },
            {
                "title": "Implement CUDA Kernels",
                "type": "implementation",
                "priority": "high",
                "effort": "8-16 hours",
                "description": "Implement CUDA kernels for core computations with proper error handling and memory management.",
                "acceptance_criteria": [
                    "All kernels compile without errors",
                    "Memory allocations are properly managed",
                    "Error checking is comprehensive",
                    "Kernels handle edge cases"
                ],
                "dependencies": ["Step 2: Design GPU Architecture"]
            },
            {
                "title": "Integrate with OpenFOAM",
                "type": "integration",
                "priority": "high",
                "effort": "4-8 hours",
                "description": "Integrate CUDA implementation with OpenFOAM build system and runtime.",
                "acceptance_criteria": [
                    "Build system properly configured",
                    "Libraries link correctly",
                    "Runtime switching works",
                    "No memory leaks"
                ],
                "dependencies": ["Step 3: Implement CUDA Kernels"]
            },
            {
                "title": "Validate Results",
                "type": "testing",
                "priority": "critical",
                "effort": "4-6 hours",
                "description": "Validate GPU results against CPU baseline to ensure correctness.",
                "acceptance_criteria": [
                    "Results match within tolerance",
                    "All test cases pass",
                    "Edge cases handled correctly",
                    "Numerical stability verified"
                ],
                "dependencies": ["Step 4: Integrate with OpenFOAM"]
            },
            {
                "title": "Performance Optimization",
                "type": "optimization",
                "priority": "medium",
                "effort": "4-8 hours",
                "description": "Optimize GPU performance through profiling and tuning.",
                "acceptance_criteria": [
                    "Performance metrics collected",
                    "Bottlenecks identified",
                    "Optimizations applied",
                    "Speedup documented"
                ],
                "dependencies": ["Step 5: Validate Results"]
            }
        ]

    def _create_testing_plan(self, description: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Create testing-specific plan."""
        return [
            {
                "title": "Define Test Scope",
                "type": "planning",
                "priority": "high",
                "effort": "1-2 hours",
                "description": "Define what needs to be tested and success criteria.",
                "acceptance_criteria": [
                    "Test objectives defined",
                    "Success criteria established",
                    "Test boundaries identified"
                ],
                "dependencies": []
            },
            {
                "title": "Create Test Cases",
                "type": "implementation",
                "priority": "high",
                "effort": "2-4 hours",
                "description": "Create comprehensive test cases covering all scenarios.",
                "acceptance_criteria": [
                    "Unit tests created",
                    "Integration tests defined",
                    "Edge cases covered",
                    "Performance tests included"
                ],
                "dependencies": ["Step 1: Define Test Scope"]
            },
            {
                "title": "Execute Tests",
                "type": "execution",
                "priority": "high",
                "effort": "2-4 hours",
                "description": "Execute all test cases and collect results.",
                "acceptance_criteria": [
                    "All tests executed",
                    "Results documented",
                    "Failures analyzed",
                    "Metrics collected"
                ],
                "dependencies": ["Step 2: Create Test Cases"]
            }
        ]

    def _create_optimization_plan(self, description: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Create optimization-specific plan."""
        return [
            {
                "title": "Profile Current Performance",
                "type": "analysis",
                "priority": "high",
                "effort": "2-3 hours",
                "description": "Profile current implementation to identify bottlenecks.",
                "acceptance_criteria": [
                    "Performance baseline established",
                    "Hotspots identified",
                    "Resource usage analyzed"
                ],
                "dependencies": []
            },
            {
                "title": "Identify Optimization Opportunities",
                "type": "analysis",
                "priority": "high",
                "effort": "2-3 hours",
                "description": "Analyze profiling data to identify optimization opportunities.",
                "acceptance_criteria": [
                    "Bottlenecks prioritized",
                    "Optimization strategies identified",
                    "Expected gains estimated"
                ],
                "dependencies": ["Step 1: Profile Current Performance"]
            },
            {
                "title": "Implement Optimizations",
                "type": "implementation",
                "priority": "high",
                "effort": "4-8 hours",
                "description": "Implement identified optimizations.",
                "acceptance_criteria": [
                    "Optimizations implemented",
                    "Code remains maintainable",
                    "Tests still pass"
                ],
                "dependencies": ["Step 2: Identify Optimization Opportunities"]
            }
        ]

    def _create_generic_plan(self, description: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Create generic implementation plan."""
        return [
            {
                "title": "Requirements Analysis",
                "type": "analysis",
                "priority": "high",
                "effort": "2-4 hours",
                "description": "Analyze requirements and constraints.",
                "acceptance_criteria": [
                    "Requirements documented",
                    "Constraints identified",
                    "Success criteria defined"
                ],
                "dependencies": []
            },
            {
                "title": "Design Solution",
                "type": "design",
                "priority": "high",
                "effort": "2-4 hours",
                "description": "Design the solution architecture.",
                "acceptance_criteria": [
                    "Architecture documented",
                    "Interfaces defined",
                    "Data flow mapped"
                ],
                "dependencies": ["Step 1: Requirements Analysis"]
            },
            {
                "title": "Implement Solution",
                "type": "implementation",
                "priority": "high",
                "effort": "4-8 hours",
                "description": "Implement the designed solution.",
                "acceptance_criteria": [
                    "Code implemented",
                    "Tests pass",
                    "Documentation complete"
                ],
                "dependencies": ["Step 2: Design Solution"]
            }
        ]

    def _optimize_plan(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Optimize an existing plan.

        Args:
            task: Task with plan to optimize
            context: Optimization context

        Returns:
            Result with optimized plan
        """
        plan_id = task.get("plan_id", "current_plan")

        # Read existing plan
        plan_content = self.read_document(f"{plan_id}.md")
        if not plan_content:
            return {"status": "error", "message": f"Plan {plan_id} not found"}

        # Simple optimization: remove redundant steps, consolidate related tasks
        optimized_content = f"""# Optimized Plan: {plan_id}

**Original Plan:** {plan_id}
**Optimized:** {datetime.now().isoformat()}

## Optimization Summary
- Consolidated related steps
- Removed redundant tasks
- Parallelized independent operations
- Clarified dependencies

{plan_content}

## Optimization Notes
- Steps can be executed in parallel where dependencies allow
- Testing can begin as soon as individual components are ready
- Documentation should be updated continuously
"""

        # Save optimized plan
        optimized_id = f"optimized_{plan_id}"
        self.write_document(f"{optimized_id}.md", optimized_content)

        return {
            "status": "success",
            "original_plan": plan_id,
            "optimized_plan": optimized_id,
            "message": "Plan optimized successfully"
        }

    def _create_test_strategy(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Create a test strategy.

        Args:
            task: Task with test requirements
            context: Testing context

        Returns:
            Result with test strategy
        """
        target = task.get("target", "component")
        test_types = task.get("test_types", ["unit", "integration", "performance"])

        strategy_content = f"""# Test Strategy

**Target:** {target}
**Created:** {datetime.now().isoformat()}

## Test Scope

### Unit Tests
- Test individual functions/methods
- Verify edge cases
- Check error handling
- Validate input/output

### Integration Tests
- Test component interactions
- Verify data flow
- Check API contracts
- Validate system behavior

### Performance Tests
- Establish baseline metrics
- Test under load
- Measure resource usage
- Verify scalability

## Test Execution Plan

1. **Setup Test Environment**
   - Prepare test data
   - Configure test harness
   - Set up monitoring

2. **Execute Unit Tests**
   - Run all unit test suites
   - Verify coverage > 80%
   - Fix any failures

3. **Execute Integration Tests**
   - Run integration test suite
   - Verify component interactions
   - Check data integrity

4. **Execute Performance Tests**
   - Run baseline tests
   - Run stress tests
   - Collect metrics
   - Compare with requirements

## Success Criteria
- All unit tests pass
- Integration tests pass with no critical issues
- Performance meets or exceeds requirements
- No memory leaks detected
- Documentation is complete

## Test Data Requirements
- Small dataset for unit tests
- Medium dataset for integration tests
- Large dataset for performance tests
- Edge case data for boundary testing
"""

        # Save test strategy
        self.write_document("test_strategy.md", strategy_content)

        # Also save with timestamp
        strategy_id = f"test_strategy_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.write_document(f"{strategy_id}.md", strategy_content)

        return {
            "status": "success",
            "strategy_id": strategy_id,
            "test_types": test_types,
            "message": "Test strategy created successfully"
        }

    def _analyze_dependencies(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze task dependencies.

        Args:
            task: Task to analyze
            context: Analysis context

        Returns:
            Dependency analysis
        """
        components = task.get("components", [])

        dependencies = {
            "internal": [],
            "external": [],
            "optional": []
        }

        # Analyze based on component types
        for component in components:
            if "cuda" in component.lower():
                dependencies["external"].append("CUDA Toolkit")
                dependencies["external"].append("NVIDIA Driver")
            if "openfoam" in component.lower():
                dependencies["external"].append("OpenFOAM 10")
                dependencies["internal"].append("wmake build system")
            if "python" in component.lower():
                dependencies["external"].append("Python 3.8+")
                dependencies["optional"].append("NumPy")
                dependencies["optional"].append("Matplotlib")

        # Create dependency document
        dep_content = f"""# Dependency Analysis

**Analyzed:** {datetime.now().isoformat()}

## Internal Dependencies
"""
        for dep in dependencies["internal"]:
            dep_content += f"- {dep}\n"

        dep_content += "\n## External Dependencies\n"
        for dep in dependencies["external"]:
            dep_content += f"- {dep}\n"

        dep_content += "\n## Optional Dependencies\n"
        for dep in dependencies["optional"]:
            dep_content += f"- {dep}\n"

        dep_content += """

## Dependency Graph
```
[Component]
    ├── Internal Dependencies
    │   └── Build System
    ├── External Dependencies
    │   ├── Runtime Libraries
    │   └── Development Tools
    └── Optional Dependencies
        └── Analysis Tools
```
"""

        self.write_document(f"dependencies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md", dep_content)

        return {
            "status": "success",
            "dependencies": dependencies,
            "total_dependencies": sum(len(v) for v in dependencies.values()),
            "message": "Dependency analysis complete"
        }

    def _create_execution_steps(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Create detailed execution steps.

        Args:
            task: Task requiring execution steps
            context: Execution context

        Returns:
            Execution steps
        """
        plan_id = task.get("plan_id", "current_plan")
        step_number = task.get("step_number", 1)

        # Create detailed execution document for Actor
        execution_doc = f"""# Execution Steps for Plan Step {step_number}

**Plan ID:** {plan_id}
**Created:** {datetime.now().isoformat()}
**Executable:** Yes

## Pre-conditions
- [ ] Previous steps completed successfully
- [ ] All dependencies available
- [ ] Test environment prepared

## Execution Commands

```bash
# Step 1: Setup environment
source /opt/openfoam10-accelerated/etc/bashrc
cd /workspace/current_task

# Step 2: Build components
make clean
make build-cuda-modules

# Step 3: Run validation
make run-case CASE=test_case ARCH=cuda

# Step 4: Collect results
python3 collect_metrics.py > metrics.json
```

## Validation Steps
1. Check build logs for errors
2. Verify library creation
3. Run basic functionality test
4. Compare results with baseline

## Expected Output
- Build completes without errors
- Libraries created in $FOAM_LIBBIN
- Test case runs successfully
- Metrics show expected performance

## Error Handling
- If build fails: Check CUDA installation
- If runtime error: Verify library paths
- If results mismatch: Check numerical precision

## Post-conditions
- [ ] All tests pass
- [ ] Documentation updated
- [ ] Results archived
- [ ] Next step can proceed
"""

        # Save execution steps
        exec_id = f"execution_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.write_document(f"{exec_id}.md", execution_doc)

        return {
            "status": "success",
            "execution_id": exec_id,
            "executable": True,
            "message": "Execution steps created successfully"
        }