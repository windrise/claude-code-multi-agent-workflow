# GPU Implementation Workflow Template

This template guides the implementation of GPU-accelerated OpenFOAM components.

## Workflow Definition

```json
{
  "name": "GPU Implementation Workflow",
  "type": "gpu_acceleration",
  "phases": [
    "analysis",
    "design",
    "implementation",
    "integration",
    "validation",
    "optimization"
  ]
}
```

## Phase 1: Analysis

**Planner Tasks:**
- Analyze existing CPU implementation
- Profile performance bottlenecks
- Identify parallelizable components
- Document data dependencies

**Actor Tasks:**
- Execute profiling commands
- Collect baseline metrics
- Generate analysis reports

**Testor Tasks:**
- Validate profiling results
- Establish performance baselines

## Phase 2: Design

**Planner Tasks:**
- Design GPU memory layout
- Plan kernel architecture
- Define data transfer strategy
- Create integration approach

**Actor Tasks:**
- Document design decisions
- Create architecture diagrams
- Write design specifications

## Phase 3: Implementation

**Planner Tasks:**
- Create detailed implementation steps
- Define build configuration
- Specify error handling

**Actor Tasks:**
- Implement CUDA kernels
- Create wrapper functions
- Modify build files
- Add error checking

**Testor Tasks:**
- Unit test individual kernels
- Verify memory management
- Check error handling

## Phase 4: Integration

**Planner Tasks:**
- Plan integration steps
- Define fallback mechanisms
- Create deployment strategy

**Actor Tasks:**
- Integrate with OpenFOAM
- Update build system
- Implement runtime switching
- Document changes

**Testor Tasks:**
- Integration testing
- Compatibility verification
- Regression testing

## Phase 5: Validation

**Planner Tasks:**
- Create validation criteria
- Define tolerance levels
- Plan comparison tests

**Actor Tasks:**
- Run validation tests
- Collect results
- Generate reports

**Testor Tasks:**
- Compare CPU vs GPU results
- Verify numerical accuracy
- Check edge cases

## Phase 6: Optimization

**Planner Tasks:**
- Identify optimization opportunities
- Plan tuning experiments
- Define performance goals

**Actor Tasks:**
- Implement optimizations
- Tune kernel parameters
- Apply best practices

**Testor Tasks:**
- Benchmark performance
- Measure speedup
- Verify optimizations

## Command Examples

Start the workflow:
```
/manager "Implement GPU-accelerated k-epsilon turbulence model" type=gpu_acceleration priority=high
```

Create implementation plan:
```
/planner create-plan "GPU k-epsilon implementation" requirements=["CUDA 11+", "OpenFOAM 10"] constraints=["Maintain CPU compatibility", "No accuracy loss"]
```

Execute implementation:
```
/actor execute execution_plan_kepsilon
```

Run validation:
```
/testor run kepsilon_validation_tests
```

## Success Criteria

- [ ] GPU implementation compiles without errors
- [ ] All tests pass
- [ ] Results match CPU within 0.1% tolerance
- [ ] Minimum 2x speedup achieved
- [ ] Documentation complete
- [ ] Code reviewed and approved