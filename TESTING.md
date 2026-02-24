# Testing Guide for StreamHub

Complete guide for testing StreamHub with pytest.

## 🚀 Quick Start

### Install Test Dependencies

```bash
cd /home/sysop/.openclaw/workspace/streamhub-refactor
pip install -r requirements.txt
```

This installs:
- `pytest` - Testing framework
- `pytest-cov` - Coverage reporting
- `pytest-mock` - Mocking utilities
- `pytest-asyncio` - Async test support
- `pytest-timeout` - Test timeout protection

### Run All Tests

```bash
# Run all tests with coverage
./run_tests.sh

# Or directly with pytest
pytest -v --cov=. --cov-report=html
```

### Run Specific Test Types

```bash
# Unit tests only (fast, no external dependencies)
./run_tests.sh unit

# Integration tests only
./run_tests.sh integration

# Fast tests only (skip slow tests)
./run_tests.sh fast

# Without coverage
./run_tests.sh all no
```

---

## 📁 Test Structure

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── test_config.py           # Configuration tests
├── test_validators.py       # Validator tests
├── test_core.py             # Core module tests
└── test_filters.py          # Filter tests
```

---

## 🧪 Test Categories

### Unit Tests (Mark: `@pytest.mark.unit`)

Fast, isolated tests with no external dependencies:

```bash
pytest -m unit -v
```

**What they test:**
- Configuration dataclasses
- Validator logic
- Filter string building
- URL parsing

**Characteristics:**
- ✅ Fast (< 0.1s each)
- ✅ No network calls
- ✅ No subprocess calls
- ✅ Fully mocked

---

### Integration Tests (Mark: `@pytest.mark.integration`)

Tests that verify component interaction:

```bash
pytest -m integration -v
```

**What they test:**
- Component integration
- Data flow between modules
- Real subprocess calls (with mocks)

**Characteristics:**
- ⏱️ Medium speed (0.1-1s each)
- ✅ Mocked external dependencies
- ✅ Real component interaction

---

### Slow Tests (Mark: `@pytest.mark.slow`)

Tests that require significant time or resources:

```bash
pytest -m slow -v
```

**What they test:**
- Real FFmpeg operations
- Real YouTube downloads
- Network operations

**Characteristics:**
- ⏱️ Slow (> 1s each)
- ⚠️ Real external dependencies
- 🔒 Not run by default

---

## 🎯 Common Test Commands

### Run Specific Test File

```bash
pytest tests/test_config.py -v
```

### Run Specific Test Class

```bash
pytest tests/test_core.py::TestYtDlpSource -v
```

### Run Specific Test Method

```bash
pytest tests/test_core.py::TestYtDlpSource::test_get_stream_success -v
```

### Run Tests Matching Pattern

```bash
# All tests with "validate" in the name
pytest -k validate -v

# All tests with "url" in the name
pytest -k url -v
```

### Run with Verbose Output

```bash
pytest -vv -s  # -s shows print statements
```

### Stop on First Failure

```bash
pytest -x
```

### Run Last Failed Tests

```bash
pytest --lf
```

---

## 📊 Coverage Reports

### Generate HTML Coverage Report

```bash
pytest --cov=. --cov-report=html
firefox htmlcov/index.html
```

### View Coverage in Terminal

```bash
pytest --cov=. --cov-report=term-missing
```

### Generate XML Report (for CI)

```bash
pytest --cov=. --cov-report=xml
```

---

## 🔧 Fixtures (conftest.py)

### Available Fixtures

```python
# Temporary directory
def test_something(temp_dir):
    # Creates and auto-cleans temp directory
    pass

# Sample URLs
def test_something(sample_urls):
    # List of valid YouTube URLs
    pass

# URLs file
def test_something(sample_urls_file):
    # Path to temp file with URLs
    pass

# Mock subprocess
def test_something(mock_subprocess):
    # Mocked subprocess.Popen
    pass

# Mock logger
def test_something(mock_logger):
    # Mock logger instance
    pass

# Stream configuration
def test_something(stream_config):
    # StreamConfig instance
    pass

# Mock logo file
def test_something(mock_logo_file):
    # Path to temp logo file
    pass
```

---

## ✍️ Writing Tests

### Example: Unit Test

```python
import pytest
from config.settings import StreamConfig

class TestStreamConfig:
    """Test StreamConfig dataclass."""
    
    def test_default_values(self):
        """Test default configuration values."""
        config = StreamConfig(destination="udp://127.0.0.1:9999")
        
        assert config.destination == "udp://127.0.0.1:9999"
        assert config.video_codec == "libx264"
    
    def test_from_env(self, monkeypatch):
        """Test loading from environment."""
        monkeypatch.setenv("STREAM_DESTINATION", "udp://192.168.1.1:9999")
        
        config = StreamConfig.from_env()
        assert config.destination == "udp://192.168.1.1:9999"
```

### Example: Test with Mocks

```python
from unittest.mock import Mock, patch

def test_get_stream_success(mock_subprocess):
    """Test successful stream retrieval."""
    from core.downloader import YtDlpSource
    
    mock_process = Mock()
    mock_process.stdout = Mock()
    mock_subprocess.return_value = mock_process
    
    source = YtDlpSource(config)
    process = source.get_stream("https://youtube.com/watch?v=123")
    
    assert process == mock_process
    mock_subprocess.assert_called_once()
```

### Example: Parametrized Test

```python
@pytest.mark.parametrize("url,expected", [
    ("https://youtube.com/watch?v=123", True),
    ("https://youtu.be/abc", True),
    ("not-a-url", False),
])
def test_url_validation(url, expected):
    """Test URL validation with multiple cases."""
    assert URLValidator.is_valid_url(url) == expected
```

### Example: Marked Test

```python
@pytest.mark.unit
def test_fast_unit_test():
    """This is a fast unit test."""
    assert True

@pytest.mark.slow
@pytest.mark.youtube
def test_slow_youtube_test():
    """This is a slow test that requires YouTube access."""
    # Real YouTube operation
    pass
```

---

## 🏆 Test Coverage Goals

| Module | Target Coverage | Current |
|--------|----------------|---------|
| `config/` | 100% | TBD |
| `core/` | 90%+ | TBD |
| `filters/` | 90%+ | TBD |
| `utils/` | 90%+ | TBD |
| `messaging/` | 80%+ | TBD |
| **Overall** | **85%+** | **TBD** |

---

## 🐛 Debugging Tests

### Show Print Output

```bash
pytest -s tests/test_config.py::TestStreamConfig::test_default_values
```

### Drop into PDB on Failure

```bash
pytest --pdb
```

### Run with Debugger

```bash
pytest --trace
```

### Show Local Variables on Failure

```bash
pytest -l
```

---

## 📋 Test Checklist

Before committing code, ensure:

- [ ] All unit tests pass
- [ ] Coverage doesn't decrease
- [ ] New features have tests
- [ ] Edge cases are covered
- [ ] Error handling is tested
- [ ] Mocks are used appropriately

---

## 🚦 CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: pytest -v --cov=. --cov-report=xml
      - uses: codecov/codecov-action@v2
```

### Run Tests in CI

```bash
# No slow tests in CI
pytest -m "not slow" -v --cov=. --cov-report=xml
```

---

## 📚 Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Pytest Mock Documentation](https://pytest-mock.readthedocs.io/)
- [Python Testing Best Practices](https://docs.python-guide.org/writing/tests/)

---

## 🎯 Quick Reference

```bash
# All tests
./run_tests.sh

# Unit only
./run_tests.sh unit

# No coverage
./run_tests.sh all no

# Specific file
pytest tests/test_config.py -v

# Specific test
pytest tests/test_config.py::TestStreamConfig::test_default_values -v

# With coverage
pytest --cov=. --cov-report=html

# Stop on first failure
pytest -x

# Verbose with output
pytest -vv -s

# Run last failed
pytest --lf
```

---

**Happy Testing! 🧪**
