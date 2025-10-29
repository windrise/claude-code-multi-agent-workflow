# Testor Command

Run rigorous tests and benchmarks with the Testor agent.

## Usage
`/testor run <test_id>`
`/testor benchmark <target>`

## Examples
```
/testor run test_strategy_20241029_123456
/testor benchmark gpu_matrix_operations
```

## Actions

The Testor agent will:
1. Execute test plans created by the Planner
2. Run performance benchmarks
3. Validate outputs against expectations
4. Compare results (e.g., CPU vs GPU)
5. Generate comprehensive test reports
6. Track performance metrics

## Test Types
- **Unit Tests** - Individual component testing
- **Integration Tests** - System integration validation
- **Performance Tests** - Speed and resource usage
- **Comparison Tests** - CPU vs GPU validation
- **Benchmarks** - Performance measurements

## Python Implementation

```python
import sys
sys.path.append('/home/deepflame/openfoam-docker')
from agents.testor import TestorAgent

# Initialize and execute
testor = TestorAgent()
task = {
    "action": "run_test",
    "test_id": "{test_id}"
}
result = testor.execute(task)
print(result)
```

## Documentation
All Testor outputs will be saved to:
- `doc/testor/test_report.md` - Current test report
- `doc/testor/test_report_*.md` - Timestamped test reports
- `doc/testor/performance_metrics.json` - Performance data
- `doc/testor/benchmark_*.md` - Benchmark reports
- `doc/testor/comparison_*.md` - Comparison reports