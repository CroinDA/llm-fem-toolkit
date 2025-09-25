#!/usr/bin/env python3
"""
🎛️ 단순화된 NLP 엔진 관리자

LLMAgent 직접 사용, 모든 설정은 llm_agent.py에서 관리
"""

import logging
from typing import Dict, Any, Optional
from .llm_agent import LLMAgent

logger = logging.getLogger(__name__)

class EngineManager:
    """
    단순화된 NLP 엔진 관리자
    LLMAgent 직접 사용
    """
    
    def __init__(self):
        """엔진 매니저 초기화 - LLMAgent 직접 사용"""
        logger.info("🔧 LLM Agent 초기화 중...")
        
        try:
            self.engines = {}
            self.active_engine = 'llm_agent'
            
            # LLM Agent 직접 사용
            self.engines['llm_agent'] = LLMAgent()
            logger.info("✅ LLM Agent 초기화 완료")
            
        except Exception as e:
            logger.error(f"❌ LLM Agent 초기화 실패: {e}")
            raise RuntimeError("LLM Agent 초기화 실패")
    
    def process(self, user_input: str) -> Dict[str, Any]:
        """자연어 처리 메인 함수"""
        if not self.engines or not self.active_engine:
            return {
                'command': 'unknown',
                'source_file': None,
                'confidence': 0.0,
                'reasoning': "엔진 사용 불가",
                'error': "사용 가능한 엔진이 없습니다"
            }
        
        # 활성 엔진으로 처리
        return self.engines[self.active_engine].process_natural_language(user_input)
    
    def list_files(self) -> list:
        """파일 목록 반환"""
        if self.engines and self.active_engine:
            return self.engines[self.active_engine].list_files()
        return []
    
    def get_help_message(self) -> str:
        """도움말 메시지 반환"""
        if self.engines and self.active_engine:
            return self.engines[self.active_engine].get_help_message()
        return "엔진을 사용할 수 없습니다."