# 🤝 Contributing to LLM-FEM-Toolkit

We welcome contributions! This guide will help you get started.

## 🚀 Getting Started

### 1. Fork and Clone
```bash
# Fork the repository on GitHub
# Then clone your fork
git clone https://github.com/your-username/llm-fem-toolkit.git
cd llm-fem-toolkit

# Add upstream remote
git remote add upstream https://github.com/original-author/llm-fem-toolkit.git
```

### 2. Development Setup
```bash
# Create development environment
python -m venv dev-env
source dev-env/bin/activate  # Linux/macOS
# dev-env\Scripts\activate   # Windows

# Install development dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

### 3. Development Dependencies
```bash
# Create requirements-dev.txt
cat > requirements-dev.txt << EOF
# Development tools
black>=22.0.0
flake8>=4.0.0
mypy>=0.950
pytest>=7.0.0
pytest-cov>=3.0.0
pytest-mock>=3.7.0

# Documentation
sphinx>=4.5.0
sphinx-rtd-theme>=1.0.0

# Code quality
pre-commit>=2.17.0
isort>=5.10.0

# Testing utilities
factory-boy>=3.2.0
faker>=13.0.0
EOF

pip install -r requirements-dev.txt
```

## 📝 Development Workflow

### Branch Strategy
```bash
# Create feature branch
git checkout -b feature/amazing-feature
git checkout -b bugfix/fix-issue-123
git checkout -b docs/update-readme
```

### Commit Convention
Use conventional commits for clear history:

```bash
# Features
git commit -m "✨ feat: add new NLP engine"
git commit -m "🚀 feat(nlp): improve pattern matching"

# Bug fixes
git commit -m "🐛 fix: handle empty file input"
git commit -m "🔧 fix(converter): resolve mesh validation error"

# Documentation
git commit -m "📚 docs: update installation guide"
git commit -m "📝 docs(api): add handler examples"

# Performance
git commit -m "⚡ perf: optimize mesh processing"

# Refactoring
git commit -m "♻️ refactor: reorganize handler structure"

# Tests
git commit -m "🧪 test: add converter unit tests"

# CI/CD
git commit -m "👷 ci: add GitHub Actions workflow"
```

## 🧪 Testing

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=ai_converters --cov-report=html

# Run specific test file
pytest tests/test_converter.py

# Run specific test
pytest tests/test_converter.py::test_nas_conversion
```

### Writing Tests
```python
# tests/test_example.py
import pytest
from ai_converters.core.llm import LLMProcessor

class TestLLMProcessor:
    def setup_method(self):
        """Setup for each test method"""
        self.processor = LLMProcessor()
    
    def test_help_command(self):
        """Test help command processing"""
        result = self.processor.process_command("도움말")
        assert "사용법" in result
        assert len(result) > 100
    
    def test_invalid_command(self):
        """Test handling of invalid commands"""
        result = self.processor.process_command("알수없는명령")
        assert "이해하지 못했습니다" in result
    
    @pytest.mark.parametrize("command,expected", [
        ("도움말", "help"),
        ("파일 목록", "list"),
        ("cylinder.nas를 변환해", "convert"),
    ])
    def test_command_parsing(self, command, expected):
        """Test various command parsing"""
        analysis = self.processor.base.process_natural_language(command)
        assert analysis['command'] == expected
```

### Test Structure
```
tests/
├── conftest.py           # Pytest configuration
├── test_core/           # Core module tests
│   ├── test_llm.py
│   └── test_processor.py
├── test_handlers/       # Handler tests
│   ├── test_converter.py
│   ├── test_analysis.py
│   └── test_visualization.py
├── test_nlp_engines/    # NLP engine tests
│   ├── test_enhanced.py
│   ├── test_openai.py
│   └── test_basic.py
└── test_integration/    # Integration tests
    ├── test_workflows.py
    └── test_e2e.py
```

## 📊 Code Quality

### Code Style
We use Black for formatting and follow PEP 8:

```bash
# Format code
black ai_converters/

# Check formatting
black --check ai_converters/

# Sort imports
isort ai_converters/

# Lint with flake8
flake8 ai_converters/
```

### Type Hints
Use type hints for better code documentation:

```python
from typing import Dict, List, Optional, Union
from pathlib import Path

def process_file(
    input_path: Path,
    output_dir: Optional[Path] = None,
    options: Dict[str, Union[str, int]] = None
) -> Dict[str, str]:
    """
    Process mesh file with type hints.
    
    Args:
        input_path: Path to input file
        output_dir: Optional output directory
        options: Processing options
        
    Returns:
        Processing results dictionary
    """
    pass
```

### Documentation
Follow Google-style docstrings:

```python
def analyze_mesh_structure(mesh_path: Path) -> Dict[str, Any]:
    """
    Analyze mesh file structure and properties.
    
    This function examines a mesh file to extract structural information
    including node count, element types, and material properties.
    
    Args:
        mesh_path: Path to the mesh file to analyze
        
    Returns:
        Dictionary containing:
            - nodes (int): Number of nodes
            - elements (int): Number of elements
            - element_types (List[str]): Types of elements found
            - materials (List[str]): Material names
            
    Raises:
        FileNotFoundError: If mesh file doesn't exist
        ValueError: If file format is not supported
        
    Example:
        >>> from pathlib import Path
        >>> result = analyze_mesh_structure(Path("mesh.msh"))
        >>> print(f"Nodes: {result['nodes']}")
        Nodes: 1000
    """
    pass
```

## 🚀 Adding New Features

### 1. Adding New Commands
```python
# 1. Add to NLP patterns (nlp_engines/enhanced_llm_base.py)
self.command_patterns = {
    'new_command': ['새명령', 'new', 'special'],
    # ... existing patterns
}

# 2. Create handler method
class SomeHandler(EnhancedLLMBase):
    def handle_new_command(self, analysis: Dict) -> str:
        """Handle new command type"""
        # Implementation here
        return "✅ New command executed!"

# 3. Register in core processor (core/llm.py)
elif command == 'new_command':
    return self.some_handler.handle_new_command(analysis)

# 4. Add tests
def test_new_command():
    processor = LLMProcessor()
    result = processor.process_command("새명령")
    assert "New command executed" in result
```

### 2. Adding New File Formats
```python
# 1. Extend mesh_converter.py
self.supported_formats = {
    '.new_format': 'new_format_reader',
    # ... existing formats
}

def convert_new_format_to_msh(self, input_path: Path) -> Path:
    """Convert new format to MSH"""
    # Implementation here
    pass

# 2. Add tests with sample files
def test_new_format_conversion():
    converter = MeshConverter()
    result = converter.convert_file("sample.new_format")
    assert result[0]  # Success
    assert result[1].endswith('.msh')  # Output file
```

### 3. Adding New NLP Engines
```python
# 1. Create new engine (nlp_engines/my_engine.py)
class MyNLPEngine:
    def process_natural_language(self, text: str) -> Dict:
        # Implementation here
        return {
            'command': 'detected_command',
            'confidence': 0.9,
            'source_file': 'detected_file.nas'
        }

# 2. Register in enhanced_llm_base.py
try:
    from .my_engine import MyNLPEngine
    MY_ENGINE_AVAILABLE = True
except ImportError:
    MY_ENGINE_AVAILABLE = False

# 3. Add to selection logic
if MY_ENGINE_AVAILABLE and some_condition:
    self.processor = MyNLPEngine()
    self.processor_type = "MyEngine"
```

## 📚 Documentation

### API Documentation
```python
# Generate API docs with Sphinx
sphinx-quickstart docs/
# Edit docs/conf.py and docs/index.rst
sphinx-build -b html docs/ docs/_build/html/
```

### README Updates
Update relevant sections when adding features:
- Features list
- Usage examples
- Installation requirements
- Performance comparisons

## 🐛 Bug Reports

### Issue Template
```markdown
**Bug Description**
Clear description of the bug

**To Reproduce**
1. Steps to reproduce
2. Expected behavior
3. Actual behavior

**Environment**
- OS: [e.g., macOS 12.0]
- Python: [e.g., 3.9.0]
- LLM-FEM-Toolkit version: [e.g., 2.1.0]

**Additional Context**
- Error messages
- Log files
- Sample files (if applicable)
```

## 🚀 Feature Requests

### Feature Template
```markdown
**Feature Description**
Clear description of the proposed feature

**Use Case**
Why is this feature needed?

**Proposed Solution**
How should it work?

**Alternatives**
Alternative approaches considered

**Additional Context**
Mockups, examples, related issues
```

## 🔄 Pull Request Process

### Before Submitting
```bash
# Update from upstream
git fetch upstream
git rebase upstream/main

# Run full test suite
pytest
black --check ai_converters/
flake8 ai_converters/

# Update documentation if needed
# Add changelog entry if significant
```

### PR Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass
- [ ] New tests added
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Changelog updated (if applicable)
```

## 📋 Code Review Guidelines

### As a Reviewer
- Focus on logic, not style (automated tools handle style)
- Check for edge cases and error handling
- Verify tests cover new functionality
- Ensure documentation is updated
- Be constructive and helpful

### As an Author
- Respond to all feedback
- Make requested changes or explain why not
- Keep PRs focused and reasonably sized
- Update tests and docs as needed

## 🎯 Release Process

### Version Numbering
- **Major** (X.0.0): Breaking changes
- **Minor** (X.Y.0): New features, backward compatible
- **Patch** (X.Y.Z): Bug fixes

### Release Checklist
- [ ] Update version numbers
- [ ] Update CHANGELOG.md
- [ ] Run full test suite
- [ ] Create release tag
- [ ] Update documentation
- [ ] Announce release

Thank you for contributing to LLM-FEM-Toolkit! 🎉
