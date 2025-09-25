#!/usr/bin/env python3
"""
🌟 OpenAI API 기반 자연어 처리
가장 강력한 자연어 이해 능력 제공
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI 라이브러리가 설치되지 않았습니다. pip install openai")


class OpenAINLPProcessor:
    """
    OpenAI GPT 기반 자연어 처리
    가장 정교한 자연어 이해 제공
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.data_dir = Path(__file__).parent.parent.parent / "data"
        
        # API 키 설정
        if api_key:
            openai.api_key = api_key
        elif os.getenv("OPENAI_API_KEY"):
            openai.api_key = os.getenv("OPENAI_API_KEY")
        else:
            logger.warning("OpenAI API 키가 설정되지 않았습니다.")
            self.openai_available = False
            return
        
        self.openai_available = OPENAI_AVAILABLE
        
        # 사용 가능한 파일들 수집
        self.available_files = self._collect_available_files()
        
        logger.info("OpenAI NLP 프로세서 초기화 완료")
    
    def _collect_available_files(self) -> List[str]:
        """사용 가능한 파일 목록 수집"""
        files = []
        if self.data_dir.exists():
            for file_path in self.data_dir.iterdir():
                if file_path.is_file() and file_path.suffix.lower() in ['.nas', '.stl', '.msh', '.pvtu']:
                    files.append(file_path.name)
        return sorted(files)
    
    def process_natural_language(self, user_input: str) -> Dict:
        """
        OpenAI GPT를 사용한 자연어 처리
        """
        if not self.openai_available:
            return self._fallback_processing(user_input)
        
        try:
            # GPT에게 구조화된 응답 요청
            prompt = self._create_prompt(user_input)
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",  # 또는 "gpt-4"
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.1  # 일관된 결과를 위해 낮은 temperature
            )
            
            # 응답 파싱
            result = self._parse_gpt_response(response.choices[0].message.content)
            
            # 파일명 보정
            if result.get('source_file'):
                corrected_file = self._find_best_matching_file(result['source_file'])
                if corrected_file:
                    result['source_file'] = corrected_file
            
            logger.info(f"OpenAI 분석 결과: {result}")
            return result
            
        except Exception as e:
            logger.error(f"OpenAI API 오류: {e}")
            return self._fallback_processing(user_input)
    
    def _get_system_prompt(self) -> str:
        """시스템 프롬프트 정의"""
        return f"""당신은 FEM 시뮬레이션 전문 AI 어시스턴트입니다.
사용자의 자연어 입력을 분석하여 다음 작업 중 하나로 분류해주세요:

1. convert: 메시 파일 변환 (.nas/.stl → .msh)
2. analyze: 파일 분석 및 검사
3. simulate: FrontISTR을 사용한 FEM 해석
4. visualize: ParaView를 사용한 시각화
5. full_process: 전체 프로세스 (변환→해석→시각화)
6. list: 파일 목록 확인
7. help: 도움말 요청

사용 가능한 파일들:
{', '.join(self.available_files)}

응답은 반드시 다음 JSON 형식으로 해주세요:
{{
    "command": "작업유형",
    "source_file": "파일명 또는 null",
    "confidence": 0.0-1.0,
    "reasoning": "판단 이유"
}}

파일명은 사용 가능한 파일 목록에서 가장 유사한 것을 선택하세요.
오타가 있다면 자동으로 보정해주세요."""
    
    def _create_prompt(self, user_input: str) -> str:
        """사용자 입력을 위한 프롬프트 생성"""
        return f"""사용자 입력: "{user_input}"

이 입력을 분석하여 JSON 형식으로 응답해주세요."""
    
    def _parse_gpt_response(self, response_text: str) -> Dict:
        """GPT 응답 파싱"""
        try:
            # JSON 부분 추출
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response_text[start_idx:end_idx]
                result = json.loads(json_str)
                
                # 기본값 설정
                return {
                    'command': result.get('command', 'unknown'),
                    'source_file': result.get('source_file'),
                    'target_file': None,
                    'file_type': self._get_file_type(result.get('source_file')),
                    'confidence': float(result.get('confidence', 0.0)),
                    'reasoning': result.get('reasoning', '')
                }
            else:
                raise ValueError("JSON 형식을 찾을 수 없음")
                
        except Exception as e:
            logger.error(f"GPT 응답 파싱 오류: {e}")
            logger.error(f"응답 내용: {response_text}")
            return self._fallback_processing("")
    
    def _get_file_type(self, filename: Optional[str]) -> Optional[str]:
        """파일 확장자 추출"""
        if filename:
            return Path(filename).suffix[1:].lower()
        return None
    
    def _find_best_matching_file(self, mentioned_file: str) -> Optional[str]:
        """언급된 파일명과 가장 유사한 실제 파일 찾기"""
        if not mentioned_file:
            return None
        
        mentioned_lower = mentioned_file.lower()
        
        # 정확한 매치 확인
        for available_file in self.available_files:
            if available_file.lower() == mentioned_lower:
                return available_file
        
        # 부분 매치 확인
        for available_file in self.available_files:
            available_lower = available_file.lower()
            
            # 파일명이 언급된 이름을 포함하거나 그 반대
            if mentioned_lower in available_lower or available_lower in mentioned_lower:
                return available_file
            
            # 확장자 제외한 이름 비교
            mentioned_stem = Path(mentioned_file).stem.lower()
            available_stem = Path(available_file).stem.lower()
            
            if mentioned_stem in available_stem or available_stem in mentioned_stem:
                return available_file
        
        # 유사도 기반 매칭 (간단한 버전)
        best_match = None
        best_score = 0.0
        
        for available_file in self.available_files:
            score = self._calculate_similarity(mentioned_lower, available_file.lower())
            if score > best_score and score > 0.6:  # 60% 이상 유사도
                best_score = score
                best_match = available_file
        
        return best_match
    
    def _calculate_similarity(self, s1: str, s2: str) -> float:
        """간단한 유사도 계산"""
        if not s1 or not s2:
            return 0.0
        
        # 공통 문자 비율
        common_chars = sum(1 for c in s1 if c in s2)
        max_len = max(len(s1), len(s2))
        
        return common_chars / max_len if max_len > 0 else 0.0
    
    def _fallback_processing(self, user_input: str) -> Dict:
        """OpenAI 사용 불가시 대체 처리"""
        # 기본 패턴 매칭으로 폴백
        from llm_base import LLMBase
        fallback_processor = LLMBase()
        return fallback_processor.process_natural_language(user_input)


# 사용 예제
def setup_openai_processor():
    """OpenAI 프로세서 설정 예제"""
    print("🌟 OpenAI 기반 자연어 처리 설정")
    print("=" * 50)
    
    # API 키 확인
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY 환경변수가 설정되지 않았습니다.")
        print("\n설정 방법:")
        print("1. OpenAI 계정에서 API 키 발급")
        print("2. 환경변수 설정:")
        print("   export OPENAI_API_KEY='your-api-key-here'")
        print("3. 또는 코드에서 직접 설정:")
        print("   processor = OpenAINLPProcessor(api_key='your-api-key')")
        return None
    
    processor = OpenAINLPProcessor()
    
    if processor.openai_available:
        print("✅ OpenAI 프로세서 설정 완료")
        return processor
    else:
        print("❌ OpenAI 라이브러리 설치 필요: pip install openai")
        return None


if __name__ == "__main__":
    # 테스트 코드
    processor = setup_openai_processor()
    
    if processor:
        test_inputs = [
            "cylinder_cosmol_mesh.nas를 전체 과정 실행해줘",  # 오타 있음
            "실린더를 변환하고 싶어",  # 자연스러운 표현
            "결과를 보여줘",  # 모호한 표현
            "모든 파일 목록을 알려줘",  # 목록 요청
            "도움이 필요해"  # 도움말 요청
        ]
        
        for test_input in test_inputs:
            print(f"\n입력: {test_input}")
            result = processor.process_natural_language(test_input)
            print(f"결과: {result}")
    else:
        print("OpenAI 프로세서를 설정할 수 없습니다.")
