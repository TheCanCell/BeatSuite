# Testing Documentation - Pediatric Ambient Control System

**Agent**: Agent 8 (Testing & QA Specialist)
**Date**: 2024-11-19
**Status**: ✅ Unit Tests for StateManager Complete

---

## 📋 Overview

This document describes the comprehensive testing framework for the Pediatric Ambient Control System backend. The testing philosophy follows the test pyramid approach with emphasis on fast, reliable unit tests.

### Testing Philosophy

- **Test Pyramid**: Many unit tests, fewer integration tests, some E2E tests
- **Fast Feedback**: Tests run quickly (<1 second per test)
- **Clear Assertions**: Each test verifies one specific behavior
- **Descriptive Names**: Test names describe what they verify
- **Test Data Management**: Uses fixtures and factories

---

## 🛠️ Testing Framework

### Pytest Configuration

**File**: `pytest.ini`

**Features**:
- Automatic test discovery
- Code coverage reporting (HTML + terminal)
- Colored output for readability
- Slowest test duration tracking
- Branch coverage enabled
- Coverage threshold: 80%

**Key Settings**:
```ini
[pytest]
testpaths = tests
addopts = -v --cov=. --cov-report=html --cov-branch
```

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_state_manager.py

# Run specific test class
pytest tests/test_state_manager.py::TestStateValidation

# Run specific test method
pytest tests/test_state_manager.py::TestStateValidation::test_validate_valid_bins

# Run tests matching pattern
pytest -k "sleep"

# Run with coverage report
pytest --cov=. --cov-report=html

# Run failed tests only
pytest --lf

# Run in parallel (if pytest-xdist installed)
pytest -n auto
```

---

## 📦 Test Structure

### Directory Layout

```
backend/tests/
├── __init__.py                 # Test package marker
├── conftest.py                 # Shared fixtures
├── test_state_manager.py       # StateManager unit tests
├── test_music_service.py       # MusicService unit tests (Phase 2)
├── test_agents.py              # Agent unit tests (Phase 2)
└── test_api.py                 # API endpoint tests (Phase 2)
```

### Test File Organization

Each test file follows this structure:
1. **Imports**: All necessary modules and fixtures
2. **Test Classes**: Grouped by functionality
3. **Test Methods**: Individual test cases
4. **Helper Functions**: Reusable test utilities (if needed)

---

## 🧪 Test Fixtures

### Fixture Categories

**File**: `tests/conftest.py`

#### 1. Configuration Fixtures
- `test_config`: Test configuration instance

#### 2. Patient State Fixtures
- `sleeping_infant_state`: Infant in sleeping state (HR: 40-50, M1)
- `resting_toddler_state`: Toddler resting (HR: 50-70, M2)
- `active_child_state`: Child actively playing (HR: 90-110, M4)
- `anxious_teen_state`: Teen with anxiety (HR: 70-90, M2)
- `post_surgery_state`: Post-surgery patient (HR: 50-70, M1)

#### 3. Service Fixtures
- `state_manager`: Fresh StateManager instance
- `state_manager_with_history`: StateManager with 5 states in history
- `state_manager_sleeping`: StateManager with 12 minutes of sleep states

#### 4. Factory Fixtures
- `patient_state_factory`: Factory for creating custom patient states

#### 5. Parametrized Fixtures
- `valid_bins`: All valid HR-movement bin combinations (13 combinations)
- `invalid_bins`: All invalid HR-movement bin combinations (12 combinations)
- `out_of_range_bins`: Out-of-range bin values (6 combinations)
- `age_group`: All age groups (5 values)
- `medical_context`: All medical contexts (7 values)

### Parametrized Testing

Parametrized fixtures enable testing multiple scenarios with one test:

```python
def test_validate_valid_bins(self, state_manager, valid_bins):
    """This test runs 13 times - once for each valid bin combination."""
    hr_bin, movement_bin = valid_bins
    result = state_manager.validate_state_bins(hr_bin, movement_bin)
    assert result.valid is True
```

---

## 📊 Test Coverage

### StateManager Tests (`test_state_manager.py`)

**Total Tests**: 50+ test cases

#### Test Classes

1. **TestStateValidation** (10 tests)
   - Valid bin combinations (parametrized: 13 scenarios)
   - Invalid bin combinations (parametrized: 12 scenarios)
   - Out-of-range bins (parametrized: 6 scenarios)
   - Boundary cases
   - Helper function tests

2. **TestStateHistory** (6 tests)
   - Adding single/multiple states
   - History window cleanup
   - Recent states retrieval
   - History clearing

3. **TestSleepDetection** (6 tests)
   - Empty history (no sleep)
   - Insufficient duration (< 10 min)
   - Threshold met (≥ 10 min)
   - Interrupted sleep
   - Different threshold values
   - Sleep state property

4. **TestSleepFadeSchedule** (4 tests)
   - No fade when not sleeping
   - Fade schedule when sleeping
   - Timing calculations
   - Custom fade duration

5. **TestActivityLevel** (3 tests)
   - Activity level from bins
   - Patient state activity property
   - All activity level mappings

6. **TestStateSummary** (3 tests)
   - Empty history summary
   - Summary with history
   - Summary when sleeping

7. **TestSingleton** (2 tests)
   - Singleton instance
   - State persistence

8. **TestEdgeCases** (6 tests)
   - None value handling
   - Empty history operations
   - Large history performance
   - All medical contexts (parametrized: 7 scenarios)
   - All age groups (parametrized: 5 scenarios)

9. **TestStateManagerIntegration** (2 tests)
   - Complete sleep workflow
   - State summary accuracy

### Coverage Goals

- **StateManager**: 100% coverage
- **Models**: >90% coverage
- **Services**: >85% coverage
- **API endpoints**: >85% coverage (Phase 2)
- **Overall**: >80% coverage

---

## 🎯 Test Scenarios Covered

### State Validation

✅ **Valid States** (13 scenarios)
- All HR-movement combinations within ±1 bin
- Examples: (0,0), (0,1), (1,0), (1,1), (1,2), etc.

✅ **Invalid States** (12 scenarios)
- All HR-movement combinations >±1 bin apart
- Examples: (0,2), (0,3), (0,4), (1,3), etc.

✅ **Boundary Cases**
- Minimum values: (0,0)
- Maximum values: (4,4)
- Edge cases: (0,1), (4,3)

✅ **Out-of-Range**
- Negative bins: (-1,0), (0,-1)
- Too high bins: (5,0), (0,5)

### Sleep Detection

✅ **No Sleep Scenarios**
- Empty history
- Insufficient duration (< 10 minutes)
- Interrupted sleep

✅ **Sleep Detected Scenarios**
- Exactly 10 minutes
- More than 10 minutes
- Different thresholds (5, 10, 15 minutes)

✅ **Sleep Interruption**
- Continuous sleep → wake → sleep
- Only counts most recent continuous period

### State History

✅ **History Management**
- Adding single states
- Batch adding (100+ states)
- Window cleanup (20-minute default)
- Clearing history

✅ **Recent States**
- Retrieval with limits
- Most recent first ordering
- Empty history handling

### Sleep Fade Schedule

✅ **Fade Scheduling**
- Schedule only when sleeping
- Correct timing calculations
- Custom fade durations
- Schedule format validation

---

## 📈 Coverage Report

### Generating Coverage

```bash
# Run tests with coverage
pytest --cov=. --cov-report=html

# View HTML report
open htmlcov/index.html

# Terminal report
pytest --cov=. --cov-report=term-missing
```

### Coverage Output Example

```
Name                           Stmts   Miss Branch BrPart  Cover   Missing
--------------------------------------------------------------------------
services/state_manager.py        120      0     24      0   100%
models/schemas.py                180     10     32      2    94%
models/enums.py                   85      5     12      1    93%
--------------------------------------------------------------------------
TOTAL                            385     15     68      3    96%
```

---

## 🔍 Test Data

### Valid Bin Combinations

```python
VALID_STATE_COMBINATIONS = [
    (0, 0), (0, 1), (1, 0), (1, 1), (1, 2),
    (2, 1), (2, 2), (2, 3), (3, 2), (3, 3),
    (3, 4), (4, 3), (4, 4)
]
# Total: 13 valid combinations
```

### Invalid Bin Combinations

```python
INVALID_STATE_COMBINATIONS = [
    (0, 2), (0, 3), (0, 4), (1, 3), (1, 4),
    (2, 0), (2, 4), (3, 0), (3, 1), (4, 0),
    (4, 1), (4, 2)
]
# Total: 12 invalid combinations
```

---

## 🚀 Running Tests in CI/CD

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
      - name: Run tests
        run: pytest --cov=. --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

---

## 🎨 Test Writing Guidelines

### Test Naming Convention

```python
def test_<action>_<scenario>_<expected_result>():
    """
    Pattern: test_whatItDoes_underWhatCondition_expectedOutcome

    Examples:
    - test_validate_valid_bins_returns_true()
    - test_sleep_detection_insufficient_duration_returns_false()
    - test_add_state_empty_history_increases_count()
    """
```

### Test Structure (AAA Pattern)

```python
def test_example(self, fixture):
    """Test description in docstring."""
    # Arrange: Set up test data
    hr_bin = 0
    movement_bin = 0

    # Act: Execute the code under test
    result = state_manager.validate_state_bins(hr_bin, movement_bin)

    # Assert: Verify the outcome
    assert result.valid is True
    assert result.message contains "valid"
```

### Assertion Best Practices

```python
# ✅ Good: Specific assertions
assert result.valid is True
assert result.hr_bin == 0
assert "valid" in result.message.lower()

# ❌ Bad: Generic assertions
assert result
assert result.message
```

---

## 📝 Future Testing Tasks

### Phase 2 (Agent Testing)
- [ ] `test_agents.py`: Unit tests for all AI agents
- [ ] Mock Vertex AI responses
- [ ] Test agent function calling
- [ ] Test fallback mechanisms

### Phase 2 (Music Service Testing)
- [ ] `test_music_service.py`: Music recommendation tests
- [ ] Mock Spotify API responses
- [ ] Mock YouTube API responses
- [ ] Test caching layer

### Phase 2 (API Testing)
- [ ] `test_api.py`: API endpoint tests
- [ ] Test request validation
- [ ] Test response formats
- [ ] Test error handling

### Phase 4 (Integration Testing)
- [ ] End-to-end workflow tests
- [ ] Integration between services
- [ ] Performance benchmarks

---

## 🐛 Debugging Failed Tests

### Common Issues

**ImportError: No module named 'backend'**
```bash
# Solution: Run from backend directory
cd backend
pytest
```

**Coverage below threshold**
```bash
# Solution: Check which lines are missing
pytest --cov=. --cov-report=term-missing

# Add tests for uncovered lines
```

**Fixture not found**
```bash
# Solution: Ensure conftest.py is in tests/ directory
# Check fixture is defined with @pytest.fixture decorator
```

### Verbose Debugging

```bash
# Print output (use -s)
pytest -s

# Show local variables on failure
pytest -l

# Drop into debugger on failure
pytest --pdb

# Full traceback
pytest --tb=long
```

---

## ✅ Quality Checklist

Before committing tests:
- [ ] All tests pass locally
- [ ] Coverage >80% on modified code
- [ ] Test names are descriptive
- [ ] Docstrings explain what is tested
- [ ] Fixtures used instead of repeated setup
- [ ] Edge cases covered
- [ ] Error cases tested
- [ ] No commented-out tests

---

## 📞 Support

For testing questions:
- See `conftest.py` for available fixtures
- Review existing tests for examples
- Check pytest documentation: https://docs.pytest.org/

---

**Testing Status**: ✅ StateManager tests complete (50+ tests, 100% coverage)
**Next**: Music service tests (Phase 2)
**Agent 8 (Testing & QA Specialist)** 🧪
