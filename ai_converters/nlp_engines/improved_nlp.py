#!/usr/bin/env python3
"""
🧠 개선된 자연어 처리 시스템
더 유연하고 강력한 자연어 이해 능력 제공
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("Transformers 라이브러리가 설치되지 않았습니다.")

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class ImprovedNLPProcessor:
    """
    개선된 자연어 처리 프로세서
    여러 방법을 조합하여 더 정확한 이해 제공
    """
    
    def __init__(self):
        self.data_dir = Path(__file__).parent.parent.parent / "data"
        
        # 방법 1: 더 나은 오픈소스 LLM 모델들
        self.better_models = [
            "microsoft/DialoGPT-medium",  # 현재보다 큰 모델
            "facebook/blenderbot-400M-distill",  # 대화 특화
            "microsoft/DialoGPT-large",  # 가장 큰 버전
        ]
        
        # 방법 2: 의도 분류를 위한 경량 모델
        self.intent_classifier = None
        
        # 방법 3: 임베딩 기반 유사도 매칭
        self.embedding_model = None
        
        # 방법 4: 규칙 기반 패턴 개선
        self.enhanced_patterns = self._create_enhanced_patterns()
        
        # 방법 5: 컨텍스트 기반 파일 추천
        self.file_context = self._build_file_context()
        
        self._initialize_models()
    
    def _create_enhanced_patterns(self) -> Dict:
        """향상된 패턴 규칙 생성"""
        return {
            'convert': {
                'keywords': [
                    # 한국어
                    '변환', '바꿔', '만들어', '전환', '컨버트', '바꿔줘', '변환해줘',
                    # 영어
                    'convert', 'transform', 'change', 'make', 'create',
                    # 자연어 표현
                    '으로 바꿔', '로 변환', '을 만들어', '파일을 바꿔'
                ],
                'intent_phrases': [
                    '을 msh로', '를 메시로', 'nas를 변환', 'stl을 변환',
                    'to msh', 'to mesh', 'convert nas', 'transform stl'
                ],
                'confidence_boost': {
                    'file_mentioned': 0.3,
                    'target_format_mentioned': 0.4
                }
            },
            'analyze': {
                'keywords': [
                    '분석', '확인', '살펴', '체크', '검사', '조사', '분석해줘',
                    'analyze', 'check', 'examine', 'inspect', 'look',
                    '어떤 파일', '뭐가 있어', '파일들을'
                ],
                'intent_phrases': [
                    '파일을 분석', '메시를 확인', '뭐가 들어있는지',
                    'analyze file', 'check mesh', 'what is in'
                ]
            },
            'simulate': {
                'keywords': [
                    '해석', '시뮬레이션', '계산', '실행', '돌려', '시뮬',
                    'simulate', 'calculate', 'run', 'execute', 'solve',
                    'frontistr', 'fem', '유한요소'
                ],
                'intent_phrases': [
                    'frontistr로', '해석해줘', '시뮬레이션해줘', '계산해줘',
                    'run frontistr', 'fem analysis', 'solve with'
                ]
            },
            'visualize': {
                'keywords': [
                    '시각화', '그림', '보여줘', '화면', '그래프', '차트', '결과',
                    'visualize', 'show', 'display', 'view', 'plot', 'graph',
                    'paraview', '파라뷰'
                ],
                'intent_phrases': [
                    '결과를 보여', '시각화해줘', '그림으로', 'show result',
                    'visualize with paraview', 'display result'
                ]
            },
            'full_process': {
                'keywords': [
                    '전체', '모든', '처음부터', '끝까지', '완전', '전부', '다',
                    'full', 'complete', 'entire', 'whole', 'all', 'everything',
                    '한번에', '자동으로'
                ],
                'intent_phrases': [
                    '전체 과정', '처음부터 끝까지', '모든 단계', '완전히',
                    'full process', 'complete workflow', 'entire pipeline'
                ]
            }
        }
    
    def _build_file_context(self) -> Dict:
        """파일 컨텍스트 정보 구축"""
        context = {}
        if self.data_dir.exists():
            for file_path in self.data_dir.glob("*"):
                if file_path.is_file():
                    name = file_path.name.lower()
                    context[name] = {
                        'original_name': file_path.name,
                        'extension': file_path.suffix.lower(),
                        'keywords': self._extract_keywords_from_filename(name),
                        'size': file_path.stat().st_size
                    }
        return context
    
    def _extract_keywords_from_filename(self, filename: str) -> List[str]:
        """파일명에서 키워드 추출"""
        keywords = []
        # 언더스코어나 점으로 분리
        parts = re.split(r'[._\-]', filename.lower())
        for part in parts:
            if len(part) > 2:  # 너무 짧은 부분 제외
                keywords.append(part)
        return keywords
    
    def _initialize_models(self):
        """모델 초기화"""
        # 환경 변수로 토크나이저 병렬화 문제 해결
        os.environ['TOKENIZERS_PARALLELISM'] = 'false'
        
        # 1. 더 나은 LLM 모델 시도
        self._load_better_llm()
        
        # 2. 임베딩 모델 로드 (sentence-transformers)
        self._load_embedding_model()
        
        logger.info("개선된 NLP 프로세서 초기화 완료")
    
    def _load_better_llm(self):
        """더 나은 LLM 모델 로드"""
        if not TRANSFORMERS_AVAILABLE:
            return
        
        for model_name in self.better_models:
            try:
                logger.info(f"LLM 모델 로딩 시도: {model_name}")
                self.llm_model = pipeline(
                    "text-generation",
                    model=model_name,
                    max_new_tokens=100,
                    do_sample=True,
                    temperature=0.7,
                    device=0 if torch.cuda.is_available() else -1
                )
                logger.info(f"LLM 모델 로딩 성공: {model_name}")
                return
            except Exception as e:
                logger.warning(f"모델 {model_name} 로딩 실패: {e}")
                continue
        
        logger.warning("모든 LLM 모델 로딩 실패, 패턴 매칭 사용")
        self.llm_model = None
    
    def _load_embedding_model(self):
        """임베딩 모델 로드"""
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            return
        
        try:
            # 한국어도 지원하는 다국어 모델
            self.embedding_model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
            logger.info("임베딩 모델 로딩 완료")
        except Exception as e:
            logger.warning(f"임베딩 모델 로딩 실패: {e}")
            self.embedding_model = None
    
    def process_natural_language(self, user_input: str) -> Dict:
        """
        개선된 자연어 처리
        여러 방법을 조합하여 최고 정확도 달성
        """
        user_input = user_input.strip()
        
        # 다중 분석 방법 실행
        results = []
        
        # 방법 1: 향상된 패턴 매칭
        pattern_result = self._analyze_with_enhanced_patterns(user_input)
        results.append(('pattern', pattern_result))
        
        # 방법 2: LLM 기반 분석
        if self.llm_model:
            llm_result = self._analyze_with_llm(user_input)
            results.append(('llm', llm_result))
        
        # 방법 3: 임베딩 기반 유사도
        if self.embedding_model:
            embedding_result = self._analyze_with_embeddings(user_input)
            results.append(('embedding', embedding_result))
        
        # 방법 4: 파일 컨텍스트 기반
        context_result = self._analyze_with_context(user_input)
        results.append(('context', context_result))
        
        # 결과 통합 및 신뢰도 계산
        final_result = self._combine_results(results, user_input)
        
        logger.info(f"최종 분석 결과: {final_result}")
        return final_result
    
    def _analyze_with_enhanced_patterns(self, text: str) -> Dict:
        """향상된 패턴 매칭 분석"""
        text_lower = text.lower()
        
        result = {
            'command': 'unknown',
            'source_file': None,
            'target_file': None,
            'file_type': None,
            'confidence': 0.0,
            'reasoning': []
        }
        
        # 파일명 추출 (개선된 정규식)
        files = self._extract_filenames_enhanced(text)
        if files:
            result['source_file'] = files[0]
            result['confidence'] += 0.3
            result['reasoning'].append(f"파일 감지: {files[0]}")
        
        # 명령 분석
        best_command = 'unknown'
        best_confidence = 0.0
        best_reasoning = []
        
        for command, patterns in self.enhanced_patterns.items():
            confidence = 0.0
            reasoning = []
            
            # 키워드 매칭
            for keyword in patterns['keywords']:
                if keyword in text_lower:
                    confidence += 0.2
                    reasoning.append(f"키워드: {keyword}")
            
            # 의도 구문 매칭
            for phrase in patterns['intent_phrases']:
                if phrase in text_lower:
                    confidence += 0.4
                    reasoning.append(f"의도 구문: {phrase}")
            
            # 컨텍스트 부스트
            if 'confidence_boost' in patterns:
                if patterns['confidence_boost'].get('file_mentioned', 0) > 0 and result['source_file']:
                    confidence += patterns['confidence_boost']['file_mentioned']
                    reasoning.append("파일 언급 보너스")
            
            if confidence > best_confidence:
                best_confidence = confidence
                best_command = command
                best_reasoning = reasoning
        
        result['command'] = best_command
        result['confidence'] += best_confidence
        result['reasoning'].extend(best_reasoning)
        
        return result
    
    def _analyze_with_llm(self, text: str) -> Dict:
        """LLM 기반 분석"""
        try:
            # 더 구체적인 프롬프트 작성
            prompt = f"""
다음 사용자 입력을 분석해주세요:
"{text}"

이것은 다음 중 어떤 작업 요청인가요?
1. convert: 파일 변환 (nas/stl → msh)
2. analyze: 파일 분석
3. simulate: FrontISTR 해석/시뮬레이션
4. visualize: ParaView 시각화
5. full_process: 전체 프로세스 (변환→해석→시각화)
6. list: 파일 목록
7. help: 도움말

답변 형식: [작업유형]
"""
            
            response = self.llm_model(prompt, max_new_tokens=20)
            
            # 응답에서 명령 추출
            if response and len(response) > 0:
                generated_text = response[0]['generated_text']
                # 프롬프트 부분 제거
                answer = generated_text.replace(prompt, "").strip()
                
                # 명령 매핑
                command_mapping = {
                    'convert': ['convert', '변환', 'transform'],
                    'analyze': ['analyze', '분석', 'examine'],
                    'simulate': ['simulate', '해석', 'calculate'],
                    'visualize': ['visualize', '시각화', 'show'],
                    'full_process': ['full', '전체', 'complete'],
                    'list': ['list', '목록', 'files'],
                    'help': ['help', '도움', 'usage']
                }
                
                for cmd, keywords in command_mapping.items():
                    if any(keyword in answer.lower() for keyword in keywords):
                        return {
                            'command': cmd,
                            'confidence': 0.6,
                            'reasoning': [f"LLM 추론: {answer}"]
                        }
            
            return {'command': 'unknown', 'confidence': 0.0, 'reasoning': ['LLM 분석 실패']}
            
        except Exception as e:
            logger.warning(f"LLM 분석 오류: {e}")
            return {'command': 'unknown', 'confidence': 0.0, 'reasoning': [f'LLM 오류: {e}']}
    
    def _analyze_with_embeddings(self, text: str) -> Dict:
        """임베딩 기반 유사도 분석"""
        try:
            # 예시 문장들
            example_sentences = {
                'convert': [
                    "cylinder.nas를 변환해줘",
                    "stl 파일을 msh로 바꿔줘",
                    "파일을 변환하고 싶어"
                ],
                'analyze': [
                    "파일을 분석해줘",
                    "메시 정보를 확인해줘",
                    "어떤 파일들이 있는지 봐줘"
                ],
                'simulate': [
                    "frontistr로 해석해줘",
                    "시뮬레이션을 실행해줘",
                    "fem 계산을 해줘"
                ],
                'visualize': [
                    "결과를 시각화해줘",
                    "paraview로 보여줘",
                    "그래프를 그려줘"
                ],
                'full_process': [
                    "전체 과정을 실행해줘",
                    "처음부터 끝까지 해줘",
                    "모든 단계를 자동으로 해줘"
                ]
            }
            
            # 사용자 입력 임베딩
            user_embedding = self.embedding_model.encode([text])
            
            best_command = 'unknown'
            best_similarity = 0.0
            
            for command, examples in example_sentences.items():
                # 예시들의 임베딩 계산
                example_embeddings = self.embedding_model.encode(examples)
                
                # 유사도 계산
                similarities = np.dot(user_embedding, example_embeddings.T)[0]
                max_similarity = np.max(similarities)
                
                if max_similarity > best_similarity:
                    best_similarity = max_similarity
                    best_command = command
            
            confidence = min(best_similarity, 0.8)  # 최대 0.8로 제한
            
            return {
                'command': best_command,
                'confidence': confidence,
                'reasoning': [f"임베딩 유사도: {best_similarity:.3f}"]
            }
            
        except Exception as e:
            logger.warning(f"임베딩 분석 오류: {e}")
            return {'command': 'unknown', 'confidence': 0.0, 'reasoning': [f'임베딩 오류: {e}']}
    
    def _analyze_with_context(self, text: str) -> Dict:
        """파일 컨텍스트 기반 분석"""
        result = {
            'command': 'unknown',
            'source_file': None,
            'confidence': 0.0,
            'reasoning': []
        }
        
        text_lower = text.lower()
        
        # 파일명 유사도 검사 (오타 포함)
        for filename, info in self.file_context.items():
            # 정확한 매치
            if filename in text_lower:
                result['source_file'] = info['original_name']
                result['confidence'] += 0.5
                result['reasoning'].append(f"정확한 파일명 매치: {filename}")
                continue
            
            # 키워드 매치
            for keyword in info['keywords']:
                if keyword in text_lower and len(keyword) > 3:
                    result['source_file'] = info['original_name']
                    result['confidence'] += 0.3
                    result['reasoning'].append(f"파일 키워드 매치: {keyword}")
                    break
            
            # 레벤슈타인 거리 기반 유사도 (간단 버전)
            similarity = self._simple_similarity(filename, text_lower)
            if similarity > 0.8 and similarity < 1.0:  # 80% 이상 유사하지만 정확하지 않음
                result['source_file'] = info['original_name']
                result['confidence'] += 0.4
                result['reasoning'].append(f"파일명 유사도: {similarity:.2f}")
        
        return result
    
    def _simple_similarity(self, s1: str, s2: str) -> float:
        """간단한 문자열 유사도 계산"""
        if s1 in s2 or s2 in s1:
            shorter = min(len(s1), len(s2))
            longer = max(len(s1), len(s2))
            return shorter / longer
        return 0.0
    
    def _extract_filenames_enhanced(self, text: str) -> List[str]:
        """향상된 파일명 추출"""
        # 확장자가 있는 파일명 추출
        file_pattern = r'[\w_.\-]+\.(nas|stl|msh|inp|vtk|pvtu|dat|cnt)'
        matches = re.findall(file_pattern, text, re.IGNORECASE)
        
        files = []
        for match in re.finditer(file_pattern, text, re.IGNORECASE):
            filename = match.group()
            
            # 실제 파일 존재 확인
            if (self.data_dir / filename).exists():
                files.append(filename)
            else:
                # 유사한 파일명 찾기
                similar_file = self._find_similar_file(filename)
                if similar_file:
                    files.append(similar_file)
        
        return files
    
    def _find_similar_file(self, target_filename: str) -> Optional[str]:
        """유사한 파일명 찾기"""
        target_lower = target_filename.lower()
        
        for filename, info in self.file_context.items():
            # 확장자가 같은 파일 중에서
            if Path(target_filename).suffix.lower() == info['extension']:
                similarity = self._simple_similarity(target_lower, filename)
                if similarity > 0.8:
                    return info['original_name']
        
        return None
    
    def _combine_results(self, results: List, user_input: str) -> Dict:
        """여러 분석 결과를 통합"""
        # 가중 평균으로 신뢰도 계산
        weights = {
            'pattern': 0.3,
            'llm': 0.25,
            'embedding': 0.25,
            'context': 0.2
        }
        
        command_scores = {}
        all_files = set()
        all_reasoning = []
        
        # 각 방법의 결과 수집
        for method, result in results:
            command = result.get('command', 'unknown')
            confidence = result.get('confidence', 0.0)
            reasoning = result.get('reasoning', [])
            
            if command != 'unknown':
                if command not in command_scores:
                    command_scores[command] = 0.0
                command_scores[command] += confidence * weights.get(method, 0.1)
            
            if result.get('source_file'):
                all_files.add(result['source_file'])
            
            if reasoning:
                all_reasoning.extend([f"{method}: {r}" for r in reasoning])
        
        # 최고 점수 명령 선택
        if command_scores:
            best_command = max(command_scores.keys(), key=lambda k: command_scores[k])
            best_confidence = command_scores[best_command]
        else:
            best_command = 'unknown'
            best_confidence = 0.0
        
        # 파일 선택 (가장 많이 언급된 것)
        source_file = list(all_files)[0] if all_files else None
        
        # 파일 타입 결정
        file_type = None
        if source_file:
            file_type = Path(source_file).suffix[1:].lower()
        
        return {
            'command': best_command,
            'source_file': source_file,
            'target_file': None,
            'file_type': file_type,
            'confidence': min(best_confidence, 1.0),
            'reasoning': all_reasoning,
            'debug_scores': command_scores
        }


# 기존 LLMBase 클래스에 통합하기 위한 어댑터
class LLMBaseEnhanced:
    """기존 LLMBase와 호환되는 향상된 버전"""
    
    def __init__(self):
        self.nlp_processor = ImprovedNLPProcessor()
        # 기존 인터페이스 유지
        self.data_dir = self.nlp_processor.data_dir
    
    def process_natural_language(self, user_input: str) -> Dict:
        """기존 인터페이스와 동일"""
        result = self.nlp_processor.process_natural_language(user_input)
        
        # 기존 형식으로 변환 (reasoning 제거)
        return {
            'command': result['command'],
            'source_file': result['source_file'],
            'target_file': result['target_file'],
            'file_type': result['file_type'],
            'confidence': result['confidence']
        }
    
    def list_files(self, file_type: Optional[str] = None) -> List[str]:
        """기존 메서드 유지"""
        if not self.data_dir.exists():
            return []
        
        files = []
        for file_path in self.data_dir.iterdir():
            if file_path.is_file():
                if file_type is None or file_path.suffix.lower() == f'.{file_type}':
                    files.append(file_path.name)
        
        return sorted(files)
    
    def get_help_message(self) -> str:
        """기존 도움말 메시지"""
        return """🤖 개선된 LLM 메시 변환기 사용법

📝 자연어 명령 예시 (훨씬 더 유연해졌습니다!):

🔄 변환:
  • "cylinder_comsol_mesh.nas를 변환해줘"
  • "실린더 파일을 메시로 바꿔줘"
  • "cylinder nas 파일을 msh로 변환"
  • "실린더 파일 변환해"

⚙️ FrontISTR 해석:
  • "cylinder.msh를 해석해줘"
  • "실린더 메시를 frontistr로 계산해"
  • "cylinder 파일 시뮬레이션"

🎨 시각화:
  • "결과를 보여줘"
  • "시각화 해줘"
  • "paraview로 그림 그려줘"

🚀 전체 프로세스:
  • "cylinder.nas를 처음부터 끝까지 해줘"
  • "실린더 파일 전체 과정"
  • "cylinder 완전히 처리해"

🎯 개선 사항:
  • ✅ 오타 허용 (cosmol → comsol)
  • ✅ 자연스러운 한국어 표현
  • ✅ 파일명 부분 매칭
  • ✅ 의도 기반 이해
  • ✅ 다중 분석 방법 조합

💡 팁: 이제 훨씬 자유롭게 말할 수 있습니다!
"""


if __name__ == "__main__":
    # 테스트 코드
    processor = ImprovedNLPProcessor()
    
    test_inputs = [
        "cylinder_cosmol_mesh.nas를 전체 과정 실행해줘",  # 오타 있음
        "실린더 파일을 변환해",  # 자연스러운 표현
        "결과를 파라뷰로 보여줘",  # 시각화
        "cylinder msh 파일 해석해",  # 간단한 표현
        "전체적으로 처리해줘"  # 모호한 표현
    ]
    
    for test_input in test_inputs:
        print(f"\n입력: {test_input}")
        result = processor.process_natural_language(test_input)
        print(f"결과: {result}")
