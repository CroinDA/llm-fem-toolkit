# 🤖 LLM 기반 메시 변환기 v2.0

자연어로 조작할 수 있는 지능형 FEM 메시 변환 및 해석 시스템

## 📁 폴더 구조

```
ai_converters/
├── main.py                    # 🚀 메인 실행 파일
├── 
├── core/                     # 🧠 핵심 시스템
│   └── llm.py               # LLM 프로세서 메인 클래스
├── 
├── handlers/                 # 🔧 기능별 핸들러
│   ├── converter_handler.py  # 파일 변환 담당
│   ├── analysis_handler.py   # FrontISTR 해석 담당
│   └── visualization_handler.py # ParaView 시각화 담당
├── 
├── nlp_engines/             # 🧬 자연어 처리 엔진들
│   ├── enhanced_llm_base.py  # 통합 자동 선택 엔진 (권장)
│   ├── improved_nlp.py       # 다중 방법 조합 엔진
│   ├── openai_nlp.py        # OpenAI GPT 엔진 (최고 성능)
│   └── llm_base.py          # 기본 패턴 매칭 엔진
├── 
├── tools/                   # 🛠️ 개발/테스트 도구
│   ├── quick_check.py        # 빠른 상태 확인
│   └── test_runner.py        # 자동 테스트 실행
├── 
├── utilities/               # 🔧 유틸리티 모듈
│   ├── mesh_converter.py     # 메시 변환 핵심 로직
│   └── analyze_mesh.py       # 메시 분석 도구
├── 
├── docs/                    # 📚 문서
│   └── fem_learning_guide.md # FEM 학습 가이드
└── 
└── ../results/              # 📁 변환 및 해석 결과 출력 (명령별 폴더)
```

## 🚀 사용법

### 기본 실행
```bash
# 대화형 모드
python main.py

# 명령행 모드
python main.py "실린더 파일을 변환해"
python main.py "cylinder.nas를 전체 과정 실행해줘"
```

### 개발/테스트 도구
```bash
# 시스템 상태 확인
python tools/quick_check.py status

# 최근 결과 확인
python tools/quick_check.py results

# 빠른 테스트
python tools/quick_check.py test

# 자동 테스트 실행
python tools/test_runner.py
```

## 🧠 자연어 처리 엔진

### 🌟 Enhanced Engine (권장)
- **파일**: `nlp_engines/enhanced_llm_base.py`
- **특징**: 자동으로 최적 엔진 선택
- **우선순위**: OpenAI → Improved → Basic

### 🎯 OpenAI Engine (최고 성능)
- **파일**: `nlp_engines/openai_nlp.py`
- **설정**: `export OPENAI_API_KEY='your-key'`
- **특징**: GPT 기반 최고 정확도

### 🧪 Improved Engine (무료)
- **파일**: `nlp_engines/improved_nlp.py`
- **특징**: 다중 방법 조합, 오프라인

### 📝 Basic Engine (폴백)
- **파일**: `nlp_engines/llm_base.py`
- **특징**: 패턴 매칭, 안정성

## 📝 자연어 명령 예시

### 🔄 변환
```
"실린더 파일을 변환해"
"cylinder.nas를 msh로 바꿔줘" 
"cap 파일 변환"
```

### ⚙️ 해석
```
"cylinder.msh를 해석해줘"
"실린더 메시를 frontistr로 계산해"
"해석 실행"
```

### 🎨 시각화
```
"결과를 보여줘"
"paraview로 시각화해"
"그림으로 그려줘"
```

### 🚀 전체 프로세스
```
"cylinder.nas를 처음부터 끝까지 해줘"
"전체 과정 실행"
"완전히 처리해"
```

## ⚙️ 설정

### 환경 변수
```bash
# OpenAI 사용시 (선택)
export OPENAI_API_KEY='your-api-key-here'

# 토크나이저 병렬화 문제 해결
export TOKENIZERS_PARALLELISM=false
```

### 필수 라이브러리
```bash
pip install meshio transformers torch numpy

# OpenAI 사용시 추가
pip install openai

# 임베딩 기반 처리시 추가  
pip install sentence-transformers
```

## 🔧 개발자 가이드

### 새로운 핸들러 추가
1. `handlers/` 폴더에 새 파일 생성
2. `EnhancedLLMBase` 상속
3. `core/llm.py`에서 import 및 등록

### 새로운 NLP 엔진 추가
1. `nlp_engines/` 폴더에 새 파일 생성
2. 표준 인터페이스 구현
3. `enhanced_llm_base.py`에서 등록

### 테스트 추가
1. `tools/test_runner.py` 수정
2. 새 테스트 케이스 추가

## 📊 성능 비교

| 엔진 | 정확도 | 속도 | 비용 | 오프라인 |
|------|---------|------|------|----------|
| OpenAI | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 💰💰💰 | ❌ |
| Improved | ⭐⭐⭐⭐ | ⭐⭐ | 무료 | ✅ |
| Basic | ⭐⭐ | ⭐⭐⭐⭐⭐ | 무료 | ✅ |

## 🎯 v2.1 주요 개선사항

### ✅ 완료
- 🧠 개선된 자연어 처리 (다중 엔진)
- 📁 체계적인 폴더 구조
- 🛠️ 개발/테스트 도구 추가
- 📚 완전한 문서화
- 🔄 모듈화된 아키텍처
- 📂 Results 폴더 구조 개선 (명령별 분리)
- 🔧 auto_analyze.py 통합 (중복 제거)

### 🎯 향후 계획
- 🌐 웹 인터페이스 추가
- 🔗 Simulink 연동
- 📊 자동 보고서 생성
- 🚀 성능 최적화

## 🤝 기여하기

1. 이슈 생성
2. 기능 브랜치 생성
3. 테스트 작성 및 실행
4. Pull Request 제출

---

**MEK-lab 파트타임 프로젝트** | v2.0 | 2025.09.25
