"""
🧪 Pytest Configuration for LLM-FEM-Toolkit

This file contains shared fixtures and configuration for all tests.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
import sys

# Add ai_converters to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "ai_converters"))


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path)


@pytest.fixture
def sample_nas_content():
    """Sample NAS file content for testing."""
    return """BEGIN BULK
$ Sample mesh file for testing
GRID    1               0.0     0.0     0.0
GRID    2               1.0     0.0     0.0
GRID    3               1.0     1.0     0.0
GRID    4               0.0     1.0     0.0
GRID    5               0.0     0.0     1.0
GRID    6               1.0     0.0     1.0
GRID    7               1.0     1.0     1.0
GRID    8               0.0     1.0     1.0
CHEXA   1       1       1       2       3       4       5       6+
+       7       8
PSOLID  1       1
MAT1    1       2.1E11  0.3     7800.0
ENDDATA
"""


@pytest.fixture
def sample_nas_file(temp_dir, sample_nas_content):
    """Create a sample NAS file for testing."""
    nas_file = temp_dir / "test_cube.nas"
    nas_file.write_text(sample_nas_content)
    return nas_file


@pytest.fixture
def mock_processor():
    """Mock LLM processor for testing."""
    from unittest.mock import Mock
    
    processor = Mock()
    processor.process_command.return_value = "✅ Mock response"
    return processor


@pytest.fixture
def sample_commands():
    """Sample natural language commands for testing."""
    return [
        ("도움말", "help"),
        ("파일 목록", "list"),
        ("cube.nas를 변환해", "convert"),
        ("test.msh를 해석해줘", "simulate"),
        ("결과를 보여줘", "visualize"),
        ("cube.nas를 전체 과정 실행해줘", "full_process"),
    ]


@pytest.fixture(scope="session")
def test_data_dir():
    """Test data directory path."""
    return Path(__file__).parent / "data"


@pytest.fixture
def mock_frontistr_success():
    """Mock successful FrontISTR execution."""
    from unittest.mock import patch, Mock
    
    with patch('subprocess.run') as mock_run:
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "FrontISTR completed successfully"
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        yield mock_run


@pytest.fixture
def mock_frontistr_failure():
    """Mock failed FrontISTR execution."""
    from unittest.mock import patch, Mock
    
    with patch('subprocess.run') as mock_run:
        mock_result = Mock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "FrontISTR error occurred"
        mock_run.return_value = mock_result
        yield mock_run


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )


def pytest_collection_modifyitems(config, items):
    """Automatically mark tests based on their location."""
    for item in items:
        # Add 'unit' marker to tests in unit/ directory
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        
        # Add 'integration' marker to tests in integration/ directory
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        
        # Add 'slow' marker to performance tests
        elif "performance" in str(item.fspath):
            item.add_marker(pytest.mark.slow)
