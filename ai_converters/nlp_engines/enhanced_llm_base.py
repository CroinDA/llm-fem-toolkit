#!/usr/bin/env python3
"""
🎛️ 향상된 LLM 베이스 클래스

엔진 매니저를 통해 다중 NLP 엔진을 자동 관리하는 통합 인터페이스
"""

import os
from pathlib import Path
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)

# 이제 EngineManager를 통해 모든 엔진을 통합 관리합니다


class EnhancedLLMBase:
    """
    🎛️ 향상된 LLM 베이스 클래스 (엔진 매니저 기반)
    
    다중 엔진 자동 관리 및 fallback 시스템
    - OpenAI GPT (최고 성능)
    - HuggingFace 모델들 (균형)
    - 패턴 매칭 (fallback)
    """
    
    def __init__(self, 
                 prefer_openai: bool = True,
                 custom_model: Optional[str] = None,
                 config_file: Optional[str] = None):
        """
        향상된 NLP 시스템 초기화
        
        Args:
            prefer_openai: OpenAI API 우선 사용 여부
            custom_model: 사용자 정의 모델명 (HuggingFace)
            config_file: 설정 파일 경로
        """
        self.data_dir = Path(__file__).parent.parent.parent / "data"
        
        try:
            # 새로운 엔진 매니저 사용
            from .engine_manager import EngineManager
            
            # EngineManager 단순화 - 인수 없이 호출
            self.manager = EngineManager()
            
            self.processor_type = f"EngineManager ({self.manager.active_engine})"
            logger.info(f"🎛️ 엔진 매니저 기반 NLP 시스템 활성화")
            logger.info(f"✅ 활성 엔진: {self.manager.active_engine}")
            
        except Exception as e:
            logger.error(f"엔진 매니저 초기화 실패: {e}")
            raise RuntimeError("엔진 매니저 초기화 실패")
    
    def process_natural_language(self, user_input: str) -> Dict:
        """자연어 입력 처리"""
        if self.manager:
            return self.manager.process(user_input)
        else:
            return self.processor.process_natural_language(user_input)
    
    def list_files(self, file_type: Optional[str] = None):
        """파일 목록 반환"""
        if self.manager:
            # 엔진 매니저의 경우 첫 번째 엔진을 사용
            active_engine = self.manager.engines.get(self.manager.active_engine)
            if active_engine:
                return active_engine.list_files(file_type)
        else:
            # Fallback 처리기 사용
            return self.processor.list_files(file_type)
        return []
    
    def get_help_message(self) -> str:
        """도움말 메시지 반환"""
        if self.manager:
            return self.manager.get_help_message()
        else:
            # Fallback 처리기 사용
            base_help = self.processor.get_help_message()
            processor_info = f"""

🤖 현재 사용 중인 자연어 처리: {self.processor_type}
"""
            return base_help + processor_info
    
    def get_engine_status(self) -> Dict:
        """엔진 상태 정보 반환"""
        if self.manager:
            return self.manager.get_engine_status()
        else:
            return {
                'active_engine': 'pattern_fallback',
                'total_engines': 1,
                'available_engines': ['pattern_fallback'],
                'processor_type': self.processor_type
            }
    
    def switch_engine(self, engine_name: str) -> bool:
        """엔진 전환"""
        if self.manager:
            return self.manager.switch_engine(engine_name)
        else:
            logger.warning("엔진 매니저가 없어 엔진 전환을 할 수 없습니다")
            return False
    
    def add_custom_model(self, model_name: str) -> bool:
        """사용자 정의 모델 추가"""
        if self.manager:
            try:
                from .huggingface_engine import HuggingFaceEngine
                custom_engine = HuggingFaceEngine(model_name)
                return self.manager.add_custom_engine(f"custom_{model_name}", custom_engine)
            except Exception as e:
                logger.error(f"커스텀 모델 추가 실패: {e}")
                return False
        else:
            logger.warning("엔진 매니저가 없어 커스텀 모델을 추가할 수 없습니다")
            return False


# 편의 함수
def get_optimal_llm_base():
    """최적의 LLM 베이스 클래스 반환"""
    return EnhancedLLMBase()