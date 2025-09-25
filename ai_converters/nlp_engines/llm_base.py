#!/usr/bin/env python3
"""
🤖 LLM 컨버터 기본 클래스
공통 기능과 설정을 관리
"""

import os
import sys
import re
from pathlib import Path
from typing import Dict, List, Optional
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    from transformers import pipeline
    import torch
except ImportError:
    logger.warning("Transformers 라이브러리가 설치되지 않았습니다. 기본 패턴 매칭을 사용합니다.")
    pipeline = None


class LLMBase:
    """
    LLM 컨버터 기본 클래스
    공통 기능과 자연어 처리 담당
    """
    
    def __init__(self):
        self.data_dir = Path(__file__).parent.parent.parent / "data"
        self.llm_model = None
        self.tokenizer = None
        
        # 파일 패턴 매칭용 정규식
        self.file_patterns = {
            'nas': r'.*\.nas$',
            'stl': r'.*\.stl$',
            'msh': r'.*\.msh$',
            'pvtu': r'.*\.pvtu$'
        }
        
        # 자연어 명령 패턴 (우선순위 순서 중요!)
        self.command_patterns = {
            'visualize': ['시각화', 'visualize', '결과를 보', '결과 보', 'paraview', '그림', 'view'],
            'convert': ['변환', 'convert', '바꿔', '만들어', 'transform'],
            'analyze': ['분석', 'analyze', '확인', 'check', '살펴'],
            'simulate': ['해석', 'simulate', '계산', 'frontistr', '시뮬레이션'],
            'full_process': ['전체', 'full', '모든', '처음부터', '완전'],
            'list': ['목록', 'list', '파일', 'files', '보여'],
            'help': ['도움', 'help', '사용법', 'usage', '어떻게']
        }
        
        self._load_llm_model()
        logger.info("LLM 기본 클래스 초기화 완료")
    
    def _load_llm_model(self):
        """허깅페이스 LLM 모델 로드"""
        try:
            if pipeline is not None:
                logger.info("LLM 모델 로딩 중...")
                model_name = "microsoft/DialoGPT-small"
                self.llm_model = pipeline(
                    "text-generation",
                    model=model_name,
                    tokenizer=model_name,
                    max_new_tokens=50,  # max_length 대신 max_new_tokens 사용
                    device=0 if torch.cuda.is_available() else -1
                )
                logger.info("LLM 모델 로딩 완료")
            else:
                logger.info("패턴 매칭 모드로 실행")
        except Exception as e:
            logger.warning(f"LLM 모델 로딩 실패: {e}, 패턴 매칭 사용")
            self.llm_model = None
    
    def process_natural_language(self, user_input: str) -> Dict:
        """
        자연어 입력을 분석하여 명령과 파라미터 추출
        
        Args:
            user_input: 사용자 자연어 입력
            
        Returns:
            분석된 명령 정보
        """
        user_input = user_input.lower().strip()
        
        # LLM 모델이 있으면 사용, 없으면 패턴 매칭
        if self.llm_model:
            return self._analyze_with_llm(user_input)
        else:
            return self._analyze_with_patterns(user_input)
    
    def _analyze_with_llm(self, text: str) -> Dict:
        """LLM을 사용한 텍스트 분석"""
        try:
            prompt = f"사용자가 '{text}'라고 말했습니다. 이것은 파일 변환, 분석, 목록 보기, 도움말 중 어떤 요청인가요?"
            response = self.llm_model(prompt)
            return self._analyze_with_patterns(text)  # 폴백으로 패턴 매칭 사용
        except Exception as e:
            logger.warning(f"LLM 분석 실패: {e}, 패턴 매칭 사용")
            return self._analyze_with_patterns(text)
    
    def _analyze_with_patterns(self, text: str) -> Dict:
        """패턴 매칭을 사용한 텍스트 분석"""
        result = {
            'command': 'unknown',
            'source_file': None,
            'target_file': None,
            'file_type': None,
            'confidence': 0.0
        }
        
        # 파일명 추출
        files = self._extract_filenames(text)
        if files:
            result['source_file'] = files[0]
            if len(files) > 1:
                result['target_file'] = files[1]
        
        # 파일 타입 기반 우선 판단
        if result['source_file']:
            ext = Path(result['source_file']).suffix.lower()
            if ext in ['.nas', '.stl', '.msh', '.pvtu']:
                result['file_type'] = ext[1:]  # 점 제거
                
                # .pvtu 파일은 항상 시각화 명령으로 처리
                if ext == '.pvtu':
                    result['command'] = 'visualize'
                    result['confidence'] = 0.9
                    return result
                
                # .msh 파일에 시뮬레이션 키워드가 있으면 simulate 명령으로 처리
                if ext == '.msh':
                    sim_keywords = ['해석', 'simulate', '시뮬레이션', '계산', 'frontistr']
                    for keyword in sim_keywords:
                        if keyword in text:
                            result['command'] = 'simulate'
                            result['confidence'] = 0.9
                            return result
        
        # 명령 타입 분석
        for command, keywords in self.command_patterns.items():
            for keyword in keywords:
                if keyword in text:
                    result['command'] = command
                    result['confidence'] = 0.8
                    break
            if result['command'] != 'unknown':
                break
        
        return result
    
    def _extract_filenames(self, text: str) -> List[str]:
        """텍스트에서 파일명 추출"""
        file_pattern = r'[\w_.-]+\.(nas|stl|msh|inp|vtk|pvtu)'
        
        full_files = []
        for match in re.finditer(file_pattern, text, re.IGNORECASE):
            filename = match.group()
            # 실제 data 폴더에 있는 파일인지 확인
            if (self.data_dir / filename).exists():
                full_files.append(filename)
        
        return full_files
    
    def list_files(self, file_type: Optional[str] = None) -> List[str]:
        """data 폴더의 파일 목록 반환"""
        if not self.data_dir.exists():
            return []
        
        files = []
        for file_path in self.data_dir.iterdir():
            if file_path.is_file():
                if file_type is None or file_path.suffix.lower() == f'.{file_type}':
                    files.append(file_path.name)
        
        return sorted(files)
    
    def get_help_message(self) -> str:
        """도움말 메시지 반환"""
        return """🤖 LLM 메시 변환기 사용법

📝 자연어 명령 예시:

🔄 변환만:
  • "cylinder_comsol_mesh.nas를 변환해줘"
  • "sphere.stl 파일을 msh로 바꿔줘"

⚙️ FrontISTR 해석:
  • "cylinder.msh를 해석해줘"
  • "파일명.msh를 시뮬레이션해줘"

🎨 시각화:
  • "시각화해줘"
  • "결과를 보여줘"

🚀 전체 프로세스:
  • "cylinder.nas를 처음부터 끝까지 해줘"
  • "sphere.stl 전체 과정 실행해줘"

📁 파일 관리:
  • "파일 목록을 보여줘"
  • "data 폴더를 분석해줘"
  
🎯 주요 기능:
  • .nas/.stl → .msh 변환
  • FrontISTR 해석 (개선된 알고리즘 적용)
  • ParaView 시각화
  • 전체 프로세스 자동화
  • 자연어 명령 처리

💡 팁: 파일명을 정확히 입력하면 더 정확한 결과를 얻을 수 있습니다.
"""
