# Contributing to StreamHub

First off, thank you for considering contributing to StreamHub! It's people like you that make StreamHub such a great tool.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Commit Message Guidelines](#commit-message-guidelines)
- [Submitting Changes](#submitting-changes)

---

## Code of Conduct

### Our Pledge

We as members, contributors, and leaders pledge to make participation in our
community a harassment-free experience for everyone, regardless of age, body
size, visible or invisible disability, ethnicity, sex characteristics, gender
identity and expression, level of experience, education, socio-economic status,
nationality, personal appearance, race, religion, or sexual identity
and orientation.

### Our Standards

Examples of behavior that contributes to a positive environment:

- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

---

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues as you might find
that the problem has already been reported.

#### How Do I Submit a Bug Report?

Bug reports must include:

1. **Clear title** describing the bug
2. **Description** with:
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment details (OS, Python version, etc.)
3. **Logs** if applicable

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues.

When suggesting an enhancement:

1. **Use a clear title**
2. **Provide detailed explanation** of the feature
3. **Explain why** this would be useful
4. **Provide examples** of how it would work

---

## Development Setup

### Prerequisites

- Python 3.11+
- FFmpeg
- yt-dlp
- Git

### 1. Fork and Clone

```bash
# Fork the repository on GitHub
git clone https://github.com/YOUR_USERNAME/streamhub.git
cd streamhub
git remote add upstream https://github.com/masbr0d1n/streamhub.git
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Tests

```bash
# All tests
./run_tests.sh

# Unit tests only
./run_tests.sh unit

# With coverage
pytest --cov=. --cov-report=html
```

### 5. Create Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

---

## Coding Standards

### Python Style Guide

We follow [PEP 8](https://peps8.org/) with some modifications:

- **Line length**: Maximum 100 characters
- **Imports**: Absolute imports only (no relative imports)
- **Docstrings**: Google style docstrings
- **Type hints**: Required for all public functions/methods

### Example

```python
"""
Module docstring.

This module does something amazing.
"""
from typing import Optional

from core.interfaces import VideoSource


class CustomSource(VideoSource):
    """Custom video source implementation.
    
    This class provides a custom video source for special use cases.
    
    Attributes:
        config: Configuration object
        _active: Whether source is active
    """
    
    def __init__(self, config: Optional[Config] = None):
        """Initialize the custom source.
        
        Args:
            config: Optional configuration object
            
        Raises:
            ValueError: If configuration is invalid
        """
        self.config = config or Config.from_env()
        self._active = False
    
    def get_stream(self, url: str) -> subprocess.Popen:
        """Get video stream.
        
        Args:
            url: Video URL to stream
            
        Returns:
            Subprocess Popen object
            
        Raises:
            RuntimeError: If stream retrieval fails
        """
        pass
```

### SOLID Principles

We follow SOLID principles:

1. **Single Responsibility**: Each class has ONE job
2. **Open/Closed**: Open for extension, closed for modification
3. **Liskov Substitution**: Subtypes must be substitutable
4. **Interface Segregation**: Focused interfaces
5. **Dependency Inversion**: Depend on abstractions

### Testing

- Write tests for all new features
- Maintain test coverage above 40%
- Use pytest fixtures for shared setup
- Mock external dependencies

```python
import pytest
from core.downloader import YtDlpSource

class TestCustomFeature:
    """Test custom feature."""
    
    def test_success_case(self, mock_subprocess):
        """Test successful operation."""
        # Arrange
        source = YtDlpSource(config)
        
        # Act
        result = source.do_something()
        
        # Assert
        assert result.is_success()
```

---

## Commit Message Guidelines

We follow [Conventional Commits](https://www.conventionalcommits.org/):

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, etc.)
- **refactor**: Code refactoring
- **test**: Test changes
- **chore**: Build process or auxiliary tool changes

### Examples

```
feat(downloader): add support for custom video formats

Implement support for additional video formats beyond the default
set. This includes AVI, MKV, and MOV formats.

Closes #123
```

```
fix(validator): correct URL scheme validation

Fix issue where URLs with invalid schemes were accepted.
Now properly validates against allowed schemes.

Fixes #45
```

```
docs(readme): update installation instructions

Clarify FFmpeg installation requirements and add
troubleshooting section.
```

---

## Submitting Changes

### 1. Update Tests

Make sure all tests pass:

```bash
./run_tests.sh
```

### 2. Update Documentation

Update relevant documentation:
- README.md for user-facing changes
- MIGRATION.md for breaking changes
- CHANGELOG.md for version changes

### 3. Commit Your Changes

```bash
git add .
git commit -m "feat: add your feature description"
```

### 4. Push to GitHub

```bash
git push origin feature/your-feature-name
```

### 5. Create Pull Request

1. Go to the repository on GitHub
2. Click "Compare & pull request"
3. Provide clear description of changes
4. Link related issues
5. Request review from maintainers

### Pull Request Checklist

- [ ] Tests pass locally
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Commit messages follow conventions
- [ ] Code follows style guidelines
- [ ] No merge conflicts

---

## Development Workflow

```
1. Fork repository
2. Clone fork locally
3. Create feature branch
4. Make changes
5. Write/update tests
6. Update documentation
7. Run tests
8. Commit changes
9. Push to fork
10. Create pull request
11. Address review feedback
12. Merge into main
```

---

## Getting Help

- **Documentation**: Check README.md, MIGRATION.md, TESTING.md
- **Issues**: Search or create GitHub issue
- **Discussions**: Use GitHub Discussions for questions

---

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.

---

Thank you for contributing to StreamHub! 🎉
