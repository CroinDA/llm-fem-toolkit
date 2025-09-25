#!/usr/bin/env python3
"""
🚀 향상된 LLM 베이스 클래스
기존 시스템과 호환되면서 크게 개선된 자연어 처리
"""

import os
from pathlib import Path
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)

# 개선된 처리기들 임포트
try:
    from .improved_nlp import LLMBaseEnhanced
    IMPROVED_NLP_AVAILABLE = True
except ImportError:
    IMPROVED_NLP_AVAILABLE = False
    logger.warning("개선된 NLP 모듈 로드 실패")

try:
    from .openai_nlp import OpenAINLPProcessor
    OPENAI_NLP_AVAILABLE = True
except ImportError:
    OPENAI_NLP_AVAILABLE = False
    logger.warning("OpenAI NLP 모듈 로드 실패")


class EnhancedLLMBase:
    """
    향상된 LLM 베이스 클래스
    여러 자연어 처리 방법 중 최적의 것을 자동 선택
    """
    
    def __init__(self, prefer_openai: bool = True):
        self.data_dir = Path(__file__).parent.parent.parent / "data"
        self.processor = None
        
        # 사용할 처리기 결정 (우선순위: OpenAI > Improved > Basic)
        if prefer_openai and OPENAI_NLP_AVAILABLE and os.getenv("OPENAI_API_KEY"):
            try:
                self.processor = OpenAINLPProcessor()
                if self.processor.openai_available:
                    self.processor_type = "OpenAI"
                    logger.info("🌟 OpenAI 기반 자연어 처리 활성화")
                else:
                    raise Exception("OpenAI 초기화 실패")
            except Exception as e:
                logger.warning(f"OpenAI 프로세서 초기화 실패: {e}")
                self.processor = None
        
        if not self.processor and IMPROVED_NLP_AVAILABLE:
            try:
                self.processor = LLMBaseEnhanced()
                self.processor_type = "Enhanced"
                logger.info("🧠 향상된 자연어 처리 활성화")
            except Exception as e:
                logger.warning(f"향상된 프로세서 초기화 실패: {e}")
                self.processor = None
        
        if not self.processor:
            # 기본 처리기로 폴백
            from .llm_base import LLMBase
            self.processor = LLMBase()
            self.processor_type = "Basic"
            logger.info("📝 기본 패턴 매칭 사용")
        
        logger.info(f"✅ {self.processor_type} 자연어 처리기 초기화 완료")
    
    def process_natural_language(self, user_input: str) -> Dict:
        """자연어 입력 처리"""
        return self.processor.process_natural_language(user_input)
    
    def list_files(self, file_type: Optional[str] = None):
        """파일 목록 반환"""
        return self.processor.list_files(file_type)
    
    def get_help_message(self) -> str:
        """도움말 메시지"""
        base_help = self.processor.get_help_message()
        
        # 현재 사용 중인 처리기 정보 추가
        processor_info = f"""

🤖 현재 사용 중인 자연어 처리: {self.processor_type}
{self._get_processor_capabilities()}
"""
        
        return base_help + processor_info
    
    def _get_processor_capabilities(self) -> str:
        """처리기 능력 설명"""
        if self.processor_type == "OpenAI":
            return """
🌟 **OpenAI GPT 기반** (최고 성능):
  • 매우 자연스러운 한국어 이해
  • 오타 자동 수정
  • 문맥 기반 의도 파악
  • 복잡한 명령 처리 가능
  • 파일명 자동 추천

💰 주의: API 사용료가 발생합니다.
"""
        elif self.processor_type == "Enhanced":
            return """
🧠 **다중 방법 조합** (향상된 성능):
  • 허깅페이스 모델 + 패턴 매칭
  • 임베딩 기반 유사도 매칭
  • 오타 허용 및 파일명 추천
  • 다양한 표현 방식 지원

⚡ 완전 오프라인, 무료 사용
"""
        else:
            return """
📝 **기본 패턴 매칭**:
  • 키워드 기반 명령 인식
  • 정확한 파일명 필요
  • 제한된 표현 방식

🔧 더 나은 성능을 위해 개선된 모듈 설치를 권장합니다.
"""


# 기존 시스템에서 교체하기 위한 설정
def get_optimal_llm_base():
    """최적의 LLM 베이스 클래스 반환"""
    return EnhancedLLMBase()


if __name__ == "__main__":
    # 테스트 및 비교
    print("🔍 자연어 처리 성능 테스트")
    print("=" * 60)
    
    enhanced_base = EnhancedLLMBase()
    
    test_cases = [
        "cylinder_cosmol_mesh.nas를 전체 과정 실행해줘",  # 오타
        "실린더 파일을 변환해",  # 자연스러운 표현
        "결과를 보여줘",  # 모호한 명령
        "cap 파일 해석",  # 간단한 표현
        "모든 파일 목록"  # 목록 요청
    ]
    
    print(f"사용 중인 처리기: {enhanced_base.processor_type}")
    print()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"{i}. 입력: '{test_case}'")
        result = enhanced_base.process_natural_language(test_case)
        print(f"   결과: {result['command']} | 파일: {result.get('source_file', 'None')} | 신뢰도: {result.get('confidence', 0):.2f}")
        print()
    
    print("도움말:")
    print(enhanced_base.get_help_message())
