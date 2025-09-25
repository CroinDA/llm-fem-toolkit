#!/usr/bin/env python3
"""
🔧 기본 NLP 엔진 인터페이스

모든 NLP 엔진이 구현해야 하는 공통 인터페이스를 정의합니다.
새로운 모델을 쉽게 추가할 수 있도록 설계되었습니다.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class BaseNLPEngine(ABC):
    """
    모든 NLP 엔진의 기본 인터페이스
    
    새로운 모델을 추가하려면 이 클래스를 상속받아 구현하세요.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        NLP 엔진 초기화
        
        Args:
            config: 엔진별 설정 딕셔너리
        """
        self.config = config or {}
        self.data_dir = Path(__file__).parent.parent.parent / "data"
        self.model_name = self.__class__.__name__
        self.is_available = False
        
        try:
            self._initialize_model()
            self.is_available = True
            logger.info(f"✅ {self.model_name} 엔진 초기화 완료")
        except Exception as e:
            logger.warning(f"❌ {self.model_name} 엔진 초기화 실패: {e}")
            self.is_available = False
    
    @abstractmethod
    def _initialize_model(self):
        """
        모델 초기화 (각 엔진에서 구현)
        
        Raises:
            Exception: 초기화 실패 시
        """
        pass
    
    @abstractmethod
    def process_natural_language(self, user_input: str) -> Dict[str, Any]:
        """
        자연어 입력을 분석하여 명령과 파라미터 추출
        
        Args:
            user_input: 사용자 자연어 입력
            
        Returns:
            분석 결과 딕셔너리:
            {
                'command': str,           # 인식된 명령
                'source_file': str,       # 소스 파일명
                'target_file': str,       # 타겟 파일명 (선택적)
                'file_type': str,         # 파일 타입
                'confidence': float,      # 신뢰도 (0.0-1.0)
                'reasoning': List[str],   # 추론 과정
                'response': str           # 사용자 응답 메시지
            }
        """
        pass
    
    def list_files(self, file_type: Optional[str] = None) -> List[str]:
        """data 폴더의 파일 목록 반환 (공통 기능)"""
        if not self.data_dir.exists():
            return []
        
        files = []
        supported_extensions = ['.nas', '.stl', '.msh', '.inp', '.vtk', '.pvtu', '.bdf']
        
        for file_path in self.data_dir.iterdir():
            if file_path.is_file():
                if file_type is None:
                    if file_path.suffix.lower() in supported_extensions:
                        files.append(file_path.name)
                else:
                    if file_path.suffix.lower() == f'.{file_type}':
                        files.append(file_path.name)
        
        return sorted(files)
    
    def get_help_message(self) -> str:
        """도움말 메시지 반환 (공통 기능)"""
        return f"""🤖 {self.model_name} NLP 엔진 사용법

📝 자연어 명령 예시:

🔄 변환:
  • "cylinder.nas를 변환해줘"
  • "파일을 msh로 바꿔줘"
  • "컨버팅해줘"

⚙️ FEM 해석:
  • "cylinder.msh를 해석해줘"
  • "시뮬레이션 실행해줘"

🎨 시각화:
  • "시각화해줘"
  • "결과를 보여줘"

🚀 전체 프로세스:
  • "전체 과정 실행해줘"
  • "처음부터 끝까지 해줘"

📁 파일 관리:
  • "파일 목록 보여줘"
  • "어떤 파일들이 있어?"

💡 모델 정보: {self.model_name}
🎯 상태: {'✅ 사용 가능' if self.is_available else '❌ 사용 불가'}
"""
    
    @property
    def engine_info(self) -> Dict[str, Any]:
        """엔진 정보 반환"""
        return {
            'name': self.model_name,
            'available': self.is_available,
            'config': self.config,
            'type': self.__class__.__module__.split('.')[-1]
        }
    
    def __str__(self):
        return f"{self.model_name} ({'Available' if self.is_available else 'Unavailable'})"


class ModelConfig:
    """모델 설정 관리 클래스"""
    
    # 지원하는 오픈소스 모델들
    SUPPORTED_MODELS = {
        'dialogpt': {
            'small': 'microsoft/DialoGPT-small',
            'medium': 'microsoft/DialoGPT-medium', 
            'large': 'microsoft/DialoGPT-large'
        },
        'gpt2': {
            'small': 'gpt2',
            'medium': 'gpt2-medium',
            'large': 'gpt2-large',
            'xl': 'gpt2-xl'
        },
        'korean': {
            'kogpt2': 'skt/kogpt2-base-v2',
            'kobert': 'monologg/kobert',
            'polyglot': 'EleutherAI/polyglot-ko-5.8b'
        },
        'multilingual': {
            'mbart': 'facebook/mbart-large-cc25',
            'mt5': 'google/mt5-base',
            'bloom': 'bigscience/bloom-560m'
        }
    }
    
    @classmethod
    def get_model_path(cls, category: str, size: str) -> str:
        """모델 경로 반환"""
        return cls.SUPPORTED_MODELS.get(category, {}).get(size, '')
    
    @classmethod
    def list_available_models(cls) -> Dict[str, List[str]]:
        """사용 가능한 모델 목록 반환"""
        return {category: list(models.keys()) 
                for category, models in cls.SUPPORTED_MODELS.items()}
    
    @classmethod
    def get_recommended_config(cls, model_name: str) -> Dict[str, Any]:
        """모델별 추천 설정 반환"""
        configs = {
            'microsoft/DialoGPT-medium': {
                'max_new_tokens': 50,
                'temperature': 0.7,
                'do_sample': True,
                'pad_token_id': 50256
            },
            'gpt2': {
                'max_new_tokens': 100,
                'temperature': 0.8,
                'do_sample': True,
                'pad_token_id': 50256
            },
            'skt/kogpt2-base-v2': {
                'max_new_tokens': 80,
                'temperature': 0.6,
                'do_sample': True,
                'pad_token_id': 3
            }
        }
        
        # 기본 설정
        default_config = {
            'max_new_tokens': 50,
            'temperature': 0.7,
            'do_sample': True,
            'device': 'auto'
        }
        
        return configs.get(model_name, default_config)


# 명령 타입 정의 (공통)
COMMAND_TYPES = {
    'convert': {
        'description': '파일 형식 변환',
        'keywords': ['변환', '바꿔', '컨버팅', 'convert', 'transform', '만들어'],
        'examples': ['cylinder.nas를 변환해', '파일을 msh로 바꿔줘']
    },
    'simulate': {
        'description': 'FEM 해석/시뮬레이션',
        'keywords': ['해석', '계산', 'simulate', '시뮬레이션', 'frontistr', '분석'],
        'examples': ['메시를 해석해', 'FEM 계산해줘']
    },
    'visualize': {
        'description': '결과 시각화',
        'keywords': ['시각화', '보여줘', 'visualize', '그림', 'paraview', '결과'],
        'examples': ['결과를 보여줘', '시각화해']
    },
    'list': {
        'description': '파일 목록 조회',
        'keywords': ['목록', '파일', 'list', '보여줘', '있는', '무엇'],
        'examples': ['파일 목록', '뭐가 있어']
    },
    'help': {
        'description': '도움말',
        'keywords': ['도움', 'help', '사용법', '어떻게', '모르겠어', '방법'],
        'examples': ['사용법 알려줘', '도움말']
    },
    'full_process': {
        'description': '전체 프로세스 실행',
        'keywords': ['전체', 'full', '모든', '처음부터', '완전', '끝까지'],
        'examples': ['전체 과정 실행해', '처음부터 끝까지']
    }
}
