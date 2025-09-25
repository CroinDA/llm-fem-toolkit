#!/usr/bin/env python3
"""
🚀 LLM 메시 변환기 메인 실행 파일
새로운 폴더 구조에 맞춰 정리된 버전
"""

import sys
import os
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 메인 프로세서 임포트
from core.llm import LLMProcessor

def main():
    """메인 실행 함수"""
    print("🤖 LLM 기반 자연어 메시 변환기 (v2.0)")
    print("=" * 60)
    
    try:
        processor = LLMProcessor()
        
        if len(sys.argv) > 1:
            # 명령행 인수로 실행
            user_input = " ".join(sys.argv[1:])
            result = processor.process_command(user_input)
            print(result)
        else:
            # 대화형 모드
            print("\n💬 자연어로 명령해보세요 (종료: 'quit')")
            print("📝 예시:")
            print("  • '실린더 파일을 변환해'")
            print("  • 'cylinder.msh를 해석해줘'") 
            print("  • '결과를 보여줘'")
            print("  • 'cylinder.nas를 전체 과정 실행해줘'")
            print("  • '도움말'\n")
            
            while True:
                try:
                    user_input = input("🗣️  ").strip()
                    
                    if user_input.lower() in ['quit', '종료', 'exit']:
                        print("👋 안녕히 계세요!")
                        break
                    
                    if not user_input:
                        continue
                    
                    result = processor.process_command(user_input)
                    print(f"\n🤖 {result}\n")
                    
                except KeyboardInterrupt:
                    print("\n👋 안녕히 계세요!")
                    break
                except Exception as e:
                    print(f"\n❌ 오류: {e}\n")
                    
    except Exception as e:
        print(f"❌ 시스템 초기화 실패: {e}")
        print("🔧 다음을 확인해주세요:")
        print("  1. 필요한 라이브러리 설치 (meshio, transformers)")
        print("  2. FrontISTR 설치 및 경로 설정")
        print("  3. 권한 문제")
        sys.exit(1)

if __name__ == "__main__":
    main()
