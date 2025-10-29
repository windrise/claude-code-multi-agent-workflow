# Testing Workflow Template

Comprehensive testing workflow for OpenFOAM GPU implementations.

## Test Categories

### 1. Unit Tests
Test individual components in isolation.

```json
{
  "category": "unit",
  "targets": [
    "CUDA kernels",
    "Memory operations",
    "Helper functions",
    "Data structures"
  ],
  "coverage_goal": "80%"
}
```

### 2. Integration Tests
Test component interactions.

```json
{
  "category": "integration",
  "targets": [
    "OpenFOAM integration",
    "Build system",
    "Runtime switching",
    "Library linking"
  ]
}
```

### 3. Validation Tests
Verify correctness against CPU baseline.

```json
{
  "category": "validation",
  "cases": [
    {
      "name": "pitzDaily",
      "tolerance": 0.001,
      "metrics": ["pressure", "velocity", "turbulence"]
    },
    {
      "name": "cavity",
      "tolerance": 0.0001,
      "metrics": ["convergence", "residuals"]
    }
  ]
}
```

### 4. Performance Tests
Measure and compare performance.

```json
{
  "category": "performance",
  "benchmarks": [
    {
      "name": "matrix_operations",
      "sizes": [1000, 10000, 100000, 1000000],
      "iterations": 5,
      "metrics": ["time", "throughput", "memory"]
    }
  ]
}
```

## Test Execution Plan

### Step 1: Environment Setup
```bash
# CPU environment
source /opt/openfoam10/etc/bashrc
cd /workspace/test_cpu

# GPU environment
source /opt/openfoam10-accelerated/etc/bashrc
cd /workspace/test_gpu
```

### Step 2: Unit Testing
```bash
# Run CUDA kernel tests
make test-kernels

# Check memory operations
make test-memory

# Verify error handling
make test-errors
```

### Step 3: Integration Testing
```bash
# Test build system
make clean && make build-cuda-modules

# Verify library loading
ldd $FOAM_LIBBIN/libgpuTurbulenceModels.so

# Test runtime switching
./test_runtime_switch.sh
```

### Step 4: Validation Testing
```bash
# Run CPU baseline
make run-case CASE=pitzDaily ARCH=cpu

# Run GPU version
make run-case CASE=pitzDaily ARCH=cuda

# Compare results
python3 evals/pitzDaily/verify.py
```

### Step 5: Performance Testing
```bash
# Run benchmarks
./test_gpu_performance.sh

# Collect metrics
python3 extract_metrics.py

# Generate report
python3 generate_performance_report.py
```

## Expected Outputs

### Test Report Structure
```
doc/testor/
├── test_report_YYYYMMDD_HHMMSS.md
├── performance_metrics.json
├── validation_results.json
└── benchmark_data.csv
```

### Success Criteria
- All unit tests pass
- Integration tests complete without errors
- Validation shows < 0.1% difference from CPU
- Performance shows > 2x speedup
- No memory leaks detected
- Documentation updated

## Command Examples

Run complete test suite:
```
/testor run complete_test_suite
```

Run specific benchmark:
```
/testor benchmark gpu_matrix_operations
```

Compare CPU vs GPU:
```
/testor compare baseline=cpu_results comparison=gpu_results tolerance=0.001
```

## Troubleshooting

### Common Issues

1. **CUDA not found**
   - Check CUDA_PATH environment variable
   - Verify NVIDIA driver installation
   - Confirm GPU visibility with nvidia-smi

2. **Results mismatch**
   - Check numerical precision settings
   - Verify boundary conditions
   - Review convergence criteria

3. **Performance regression**
   - Profile with nvprof/nsys
   - Check memory transfer overhead
   - Verify kernel occupancy

4. **Build failures**
   - Check CUDA toolkit version
   - Verify OpenFOAM environment
   - Review compiler flags