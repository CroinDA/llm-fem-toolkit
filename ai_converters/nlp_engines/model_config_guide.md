# 🔧 모델 설정 가이드

## 📋 지원 모델 목록

### 🤗 HuggingFace 모델들

#### 1. DialoGPT 시리즈 (추천)
```python
# Small (117M parameters) - 빠름
engine = HuggingFaceEngine("microsoft/DialoGPT-small")

# Medium (345M parameters) - 균형 ⭐ 추천
engine = HuggingFaceEngine("microsoft/DialoGPT-medium") 

# Large (762M parameters) - 높은 성능
engine = HuggingFaceEngine("microsoft/DialoGPT-large")
```

#### 2. GPT-2 시리즈
```python
# GPT-2 Small (124M)
engine = HuggingFaceEngine("gpt2")

# GPT-2 Medium (355M)  
engine = HuggingFaceEngine("gpt2-medium")

# GPT-2 Large (774M)
engine = HuggingFaceEngine("gpt2-large")
```

#### 3. 한국어 특화 모델
```python
# SKT KoGPT-2 (한국어 최적화)
engine = HuggingFaceEngine("skt/kogpt2-base-v2")

# Polyglot-Ko (다국어 지원)
engine = HuggingFaceEngine("EleutherAI/polyglot-ko-5.8b")
```

#### 4. 다국어 모델
```python
# mBART (Facebook)
engine = HuggingFaceEngine("facebook/mbart-large-cc25")

# BLOOM (BigScience)
engine = HuggingFaceEngine("bigscience/bloom-560m")
```

### 🚀 OpenAI 모델들

```python
# GPT-3.5 Turbo (추천)
engine = OpenAIEngine(model="gpt-3.5-turbo")

# GPT-4 (최고 성능, 비쌈)
engine = OpenAIEngine(model="gpt-4")

# GPT-4 Turbo (빠른 GPT-4)
engine = OpenAIEngine(model="gpt-4-1106-preview")
```

## 🎛️ 쉬운 모델 교체 방법

### 방법 1: 환경 변수로 설정

```bash
# OpenAI 우선 사용
export OPENAI_API_KEY="your-api-key"

# 특정 HuggingFace 모델 지정
export LLM_MODEL="microsoft/DialoGPT-large"

# 실행
python ai_converters/main.py
```

### 방법 2: 코드에서 직접 설정

```python
# ai_converters/main.py 또는 원하는 파일에서

# 1. 특정 HuggingFace 모델 사용
from nlp_engines.enhanced_llm_base import EnhancedLLMBase
processor = EnhancedLLMBase(custom_model="gpt2-large")

# 2. OpenAI 우선 + 커스텀 fallback
processor = EnhancedLLMBase(
    prefer_openai=True,
    custom_model="skt/kogpt2-base-v2"
)

# 3. 완전 오프라인 (OpenAI 사용 안함)
processor = EnhancedLLMBase(prefer_openai=False)
```

### 방법 3: 설정 파일 사용

```json
// config.json
{
  "preferred_engine": "huggingface",
  "custom_model": "microsoft/DialoGPT-large",
  "engines": {
    "openai": {"enabled": false},
    "huggingface": {
      "enabled": true,
      "temperature": 0.7,
      "max_new_tokens": 80
    }
  }
}
```

```python
# 설정 파일 사용
processor = EnhancedLLMBase(config_file="config.json")
```

### 방법 4: 실시간 모델 전환

```python
from nlp_engines.engine_manager import EngineManager

# 매니저 생성
manager = EngineManager()

# 현재 상태 확인
print(manager.get_engine_status())

# 다른 모델 추가
manager.add_custom_engine("my_model", HuggingFaceEngine("gpt2-large"))

# 엔진 전환
manager.switch_engine("my_model")

# 처리
result = manager.process("파일을 변환해줘")
```

## 💡 모델 선택 가이드

### 🚀 성능 우선 (인터넷 필요)
```python
# OpenAI GPT-4 (최고 성능)
processor = EnhancedLLMBase(prefer_openai=True)
# 설정: OPENAI_API_KEY 환경변수 필요
```

### ⚖️ 균형잡힌 선택 (오프라인)
```python
# DialoGPT Medium (추천)
processor = EnhancedLLMBase(
    prefer_openai=False,
    custom_model="microsoft/DialoGPT-medium"
)
```

### 🇰🇷 한국어 최적화
```python
# KoGPT-2 (한국어 특화)
processor = EnhancedLLMBase(
    custom_model="skt/kogpt2-base-v2"
)
```

### ⚡ 속도 우선
```python
# DialoGPT Small (빠름)
processor = EnhancedLLMBase(
    custom_model="microsoft/DialoGPT-small"
)
```

### 💰 비용 절약 (완전 무료)
```python
# 패턴 매칭만 사용
from nlp_engines.pattern_engine import PatternEngine
processor = PatternEngine()
```

## 🔄 모델별 특성 비교

| 모델 | 크기 | 속도 | 정확도 | 한국어 | 비용 | 오프라인 |
|------|------|------|--------|--------|------|----------|
| **OpenAI GPT-4** | - | 🟡 | 🟢🟢🟢 | 🟢🟢🟢 | 🔴🔴🔴 | ❌ |
| **OpenAI GPT-3.5** | - | 🟢 | 🟢🟢 | 🟢🟢 | 🟡🟡 | ❌ |
| **DialoGPT-Large** | 762M | 🟡 | 🟢🟢 | 🟡 | 🟢 | ✅ |
| **DialoGPT-Medium** | 345M | 🟢 | 🟢 | 🟡 | 🟢 | ✅ |
| **DialoGPT-Small** | 117M | 🟢🟢 | 🟡 | 🟡 | 🟢 | ✅ |
| **KoGPT-2** | 125M | 🟢 | 🟢 | 🟢🟢🟢 | 🟢 | ✅ |
| **GPT-2 Large** | 774M | 🟡 | 🟢 | 🟡 | 🟢 | ✅ |
| **패턴 매칭** | - | 🟢🟢🟢 | 🟡 | 🟢 | 🟢 | ✅ |

## 🛠️ 고급 설정

### 모델별 최적 파라미터

```python
# DialoGPT 최적화
config = {
    "temperature": 0.7,        # 창의성 조절
    "max_new_tokens": 50,      # 응답 길이
    "do_sample": True,         # 샘플링 활성화
}

# GPT-2 최적화  
config = {
    "temperature": 0.8,
    "max_new_tokens": 80,
    "top_p": 0.9,             # 핵 샘플링
}

# 한국어 모델 최적화
config = {
    "temperature": 0.6,        # 더 안정적
    "max_new_tokens": 60,
}

engine = HuggingFaceEngine("model-name", config)
```

### 메모리 최적화

```python
# 메모리 부족 시
config = {
    "device_map": "auto",       # 자동 GPU 배치
    "torch_dtype": "float16",   # 메모리 절약
    "low_cpu_mem_usage": True,  # CPU 메모리 절약
}
```

### 속도 최적화

```python
# 속도 우선
config = {
    "use_cache": True,          # 캐시 사용
    "num_beams": 1,            # 빔 서치 비활성화
    "do_sample": False,        # 결정적 생성
}
```

## 🎯 실제 사용 예시

### 1. 개발 단계 (빠른 테스트)
```python
# DialoGPT Small로 빠른 테스트
processor = EnhancedLLMBase(custom_model="microsoft/DialoGPT-small")
```

### 2. 프로덕션 (성능 중요)
```python
# OpenAI GPT-3.5 (API 키 있을 때)
processor = EnhancedLLMBase(prefer_openai=True)

# 또는 DialoGPT Large (오프라인)
processor = EnhancedLLMBase(custom_model="microsoft/DialoGPT-large")
```

### 3. 한국어 전용 서비스
```python
# KoGPT-2 사용
processor = EnhancedLLMBase(custom_model="skt/kogpt2-base-v2")
```

### 4. 완전 오프라인 환경
```python
# 인터넷 없는 환경
from nlp_engines.engine_manager import create_offline_manager
manager = create_offline_manager()
```

## 🚨 주의사항

1. **메모리 사용량**: Large 모델들은 2-4GB RAM 필요
2. **다운로드 시간**: 첫 실행 시 모델 다운로드 (수분 소요)
3. **API 비용**: OpenAI 사용 시 토큰당 과금
4. **인터넷 연결**: HuggingFace 모델도 첫 다운로드시 필요

## 💻 실행 명령어

```bash
# 기본 실행 (자동 선택)
python ai_converters/main.py

# 특정 모델로 실행
LLM_MODEL="gpt2-large" python ai_converters/main.py

# OpenAI 사용
OPENAI_API_KEY="your-key" python ai_converters/main.py

# 완전 오프라인
OFFLINE_MODE=true python ai_converters/main.py
```

이제 **단 한 줄만 바꿔도** 다른 모델을 사용할 수 있습니다! 🎉
