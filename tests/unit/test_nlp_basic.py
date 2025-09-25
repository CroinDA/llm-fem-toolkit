"""
🧪 Unit Tests for Basic NLP Engine

Tests the basic pattern matching functionality.
"""

import pytest
from nlp_engines.llm_base import LLMBase


class TestLLMBase:
    """Test basic LLM functionality."""
    
    def setup_method(self):
        """Setup for each test method."""
        self.nlp = LLMBase()
    
    def test_initialization(self):
        """Test LLM base initialization."""
        assert self.nlp is not None
        assert hasattr(self.nlp, 'data_dir')
        assert hasattr(self.nlp, 'command_patterns')
    
    def test_help_command_detection(self):
        """Test help command detection."""
        test_cases = [
            "도움말",
            "help",
            "사용법",
            "어떻게 써요"
        ]
        
        for cmd in test_cases:
            result = self.nlp.process_natural_language(cmd)
            assert result['command'] == 'help'
            assert result['confidence'] > 0
    
    def test_convert_command_detection(self):
        """Test convert command detection."""
        test_cases = [
            "cylinder.nas를 변환해",
            "파일을 바꿔줘",
            "convert this file",
            "nas를 msh로"
        ]
        
        for cmd in test_cases:
            result = self.nlp.process_natural_language(cmd)
            assert result['command'] == 'convert'
    
    def test_file_extraction(self):
        """Test file name extraction from commands."""
        test_cases = [
            ("cylinder.nas를 변환해", "cylinder.nas"),
            ("test_file.stl을 바꿔줘", "test_file.stl"),
            ("sample.msh를 해석해", "sample.msh"),
        ]
        
        for cmd, expected_file in test_cases:
            result = self.nlp.process_natural_language(cmd)
            assert result.get('source_file') == expected_file
    
    def test_confidence_scoring(self):
        """Test confidence scoring for different commands."""
        # Clear commands should have higher confidence
        clear_cmd = "cylinder.nas를 변환해"
        clear_result = self.nlp.process_natural_language(clear_cmd)
        
        # Ambiguous commands should have lower confidence
        ambiguous_cmd = "뭔가 해줘"
        ambiguous_result = self.nlp.process_natural_language(ambiguous_cmd)
        
        assert clear_result['confidence'] > ambiguous_result['confidence']
    
    def test_unknown_command(self):
        """Test handling of unknown commands."""
        unknown_cmd = "완전히 알 수 없는 명령어입니다"
        result = self.nlp.process_natural_language(unknown_cmd)
        
        assert result['command'] == 'unknown'
        assert result['confidence'] == 0.0
    
    def test_empty_input(self):
        """Test handling of empty input."""
        result = self.nlp.process_natural_language("")
        assert result['command'] == 'unknown'
    
    def test_file_type_detection(self):
        """Test file type detection from extensions."""
        test_cases = [
            ("test.nas", "nas"),
            ("sample.stl", "stl"), 
            ("mesh.msh", "msh"),
            ("result.pvtu", "pvtu"),
        ]
        
        for filename, expected_type in test_cases:
            cmd = f"{filename}를 처리해"
            result = self.nlp.process_natural_language(cmd)
            assert result.get('file_type') == expected_type


class TestPatternMatching:
    """Test pattern matching functionality."""
    
    def setup_method(self):
        """Setup for each test method."""
        self.nlp = LLMBase()
    
    def test_korean_patterns(self):
        """Test Korean language patterns."""
        korean_commands = {
            "변환해": "convert",
            "해석해": "simulate", 
            "시각화해": "visualize",
            "목록 보여줘": "list",
            "전체 과정": "full_process"
        }
        
        for phrase, expected_cmd in korean_commands.items():
            result = self.nlp.process_natural_language(phrase)
            assert result['command'] == expected_cmd
    
    def test_english_patterns(self):
        """Test English language patterns."""
        english_commands = {
            "convert file": "convert",
            "analyze mesh": "analyze",
            "show results": "visualize",
            "list files": "list",
            "help me": "help"
        }
        
        for phrase, expected_cmd in english_commands.items():
            result = self.nlp.process_natural_language(phrase)
            assert result['command'] == expected_cmd
    
    def test_mixed_language(self):
        """Test mixed Korean-English patterns."""
        mixed_commands = [
            "cylinder.nas를 convert해",
            "파일을 analyze해줘",
            "mesh를 시각화해"
        ]
        
        for cmd in mixed_commands:
            result = self.nlp.process_natural_language(cmd)
            assert result['command'] != 'unknown'
    
    def test_case_insensitivity(self):
        """Test case insensitive pattern matching."""
        test_cases = [
            ("CONVERT FILE", "convert"),
            ("Help Me", "help"),
            ("LIST FILES", "list")
        ]
        
        for cmd, expected in test_cases:
            result = self.nlp.process_natural_language(cmd)
            assert result['command'] == expected


@pytest.mark.parametrize("command,expected_cmd,expected_confidence", [
    ("도움말", "help", 0.8),
    ("cylinder.nas를 변환해", "convert", 0.8),
    ("결과를 보여줘", "visualize", 0.8),
    ("알 수 없는 명령", "unknown", 0.0),
])
def test_command_recognition_parametrized(command, expected_cmd, expected_confidence):
    """Parametrized test for command recognition."""
    nlp = LLMBase()
    result = nlp.process_natural_language(command)
    
    assert result['command'] == expected_cmd
    assert result['confidence'] >= expected_confidence
