#!/usr/bin/env python3
"""
🚀 Basic Usage Examples for LLM-FEM-Toolkit

This script demonstrates basic usage patterns and API examples.
"""

import sys
from pathlib import Path

# Add ai_converters to path
sys.path.append(str(Path(__file__).parent.parent / "ai_converters"))

from core.llm import LLMProcessor


def example_basic_commands():
    """Basic command examples"""
    print("🔥 Basic Command Examples")
    print("=" * 50)
    
    processor = LLMProcessor()
    
    # Example commands
    commands = [
        "도움말",
        "파일 목록을 보여줘",
        # "cylinder.nas를 변환해",  # Uncomment if you have data
        # "결과를 보여줘",           # Uncomment after conversion
    ]
    
    for cmd in commands:
        print(f"\n💬 명령: '{cmd}'")
        try:
            result = processor.process_command(cmd)
            print(f"📤 결과: {result[:200]}...")  # First 200 chars
        except Exception as e:
            print(f"❌ 오류: {e}")


def example_api_usage():
    """API usage examples"""
    print("\n🔧 API Usage Examples")
    print("=" * 50)
    
    processor = LLMProcessor()
    
    # Direct handler access
    print("📁 Available files:")
    files = processor.base.list_files()
    for f in files[:5]:  # Show first 5
        print(f"  • {f}")
    
    # NLP engine info
    print(f"\n🧠 NLP Engine: {processor.base.processor_type}")
    
    # Test natural language processing
    test_input = "실린더 파일을 변환해"
    analysis = processor.base.process_natural_language(test_input)
    print(f"\n🔍 분석 결과:")
    print(f"  • 명령: {analysis['command']}")
    print(f"  • 파일: {analysis.get('source_file', 'None')}")
    print(f"  • 신뢰도: {analysis.get('confidence', 0):.2f}")


def example_batch_processing():
    """Batch processing example"""
    print("\n📦 Batch Processing Example")
    print("=" * 50)
    
    # Example file list (you would replace with actual files)
    sample_files = [
        "cylinder.nas",
        "sphere.stl", 
        "bracket.nas"
    ]
    
    processor = LLMProcessor()
    
    print("🔄 Simulated batch conversion:")
    for file in sample_files:
        command = f"{file}를 변환해"
        print(f"  📄 {file} → 변환 명령 생성")
        
        # In real usage, you would run:
        # result = processor.process_command(command)


def example_error_handling():
    """Error handling examples"""
    print("\n🚨 Error Handling Examples")
    print("=" * 50)
    
    processor = LLMProcessor()
    
    # Test with invalid commands
    invalid_commands = [
        "존재하지않는파일.nas를 변환해",
        "알 수 없는 명령",
        "잘못된 형식.txt를 해석해"
    ]
    
    for cmd in invalid_commands:
        print(f"\n💬 테스트: '{cmd}'")
        try:
            result = processor.process_command(cmd)
            print(f"📤 응답: {result[:100]}...")
        except Exception as e:
            print(f"❌ 예외 처리됨: {e}")


def main():
    """Main example runner"""
    print("🤖 LLM-FEM-Toolkit Examples")
    print("=" * 60)
    
    try:
        example_basic_commands()
        example_api_usage()
        example_batch_processing()
        example_error_handling()
        
        print("\n✅ All examples completed!")
        print("\n💡 Next steps:")
        print("  1. Add your .nas/.stl files to the data/ folder")
        print("  2. Try: python ../ai_converters/main.py 'your_file.nas를 변환해'")
        print("  3. Check results in the results/ folder")
        
    except Exception as e:
        print(f"\n❌ Example failed: {e}")
        print("\n🔧 Troubleshooting:")
        print("  1. Check if all dependencies are installed")
        print("  2. Verify ai_converters module is accessible")
        print("  3. Run: python ../ai_converters/tools/quick_check.py status")


if __name__ == "__main__":
    main()
