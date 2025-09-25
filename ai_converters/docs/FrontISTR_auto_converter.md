# 🔧 회사 메시 파일 → FrontISTR 자동 변환 시스템

## 📚 목차
1. [시스템 개요](#시스템-개요)
2. [기계공학 기초 지식](#기계공학-기초-지식)
3. [설치 및 설정](#설치-및-설정)
4. [사용 방법](#사용-방법)
5. [문제 해결](#문제-해결)
6. [고급 활용](#고급-활용)

---

## 시스템 개요

### 🎯 목적
- 회사에서 받은 다양한 형식의 메시 파일을 FrontISTR에서 사용할 수 있도록 자동 변환
- 복잡한 변환 과정을 클릭 몇 번으로 간소화
- FrontISTR 실행을 위한 설정 파일들도 자동 생성

### 📁 지원 파일 형식
| 입력 형식 | 설명 | 주요 소프트웨어 |
|----------|------|---------------|
| `.nas` | Nastran 형식 | COMSOL, MSC Nastran |
| `.stl` | STereoLithography | 3D 프린팅, CAD |
| `.inp` | Abaqus 형식 | Abaqus |
| `.vtk` | VTK 형식 | ParaView |

### 📤 출력 형식
- `.msh` (FrontISTR 호환 Gmsh 형식)
- 자동 생성되는 설정 파일들

---

## 기계공학 기초 지식

### 🧩 메시(Mesh)란?
실제 부품을 컴퓨터가 계산할 수 있는 작은 조각들로 나누는 것

**비유:**
```
🏠 실제 건물 → 🧱🧱🧱 레고 블록들로 만든 건물
```

**왜 필요한가?**
- 컴퓨터는 복잡한 곡면을 직접 계산할 수 없음
- 작은 조각들로 나누면 각각을 간단한 수식으로 계산 가능
- 조각이 작을수록 정확하지만 계산 시간 증가

### 🔧 FEM(유한요소법)이란?
**Finite Element Method** - 구조물의 변형과 응력을 예측하는 방법

**실생활 예시:**
1. 자동차 부품에 힘을 가했을 때 얼마나 휠까?
2. 다리에 차가 지나갈 때 어느 부분이 위험할까?
3. 휴대폰을 떨어뜨렸을 때 어디가 깨질까?

### 📊 메시 요소 타입들

#### 2D 요소 (평면)
- **Triangle (삼각형)**: 가장 기본적인 2D 요소
- **Quad (사각형)**: 더 정확하지만 복잡한 형상에 어려움

#### 3D 요소 (입체)
- **Tetra (사면체)**: 4개 점으로 이루어진 피라미드 모양
- **Hexa (육면체)**: 8개 점으로 이루어진 정육면체 모양
- **Pyramid (피라미드)**: 5개 점으로 이루어진 피라미드
- **Wedge (쐐기)**: 6개 점으로 이루어진 삼각기둥

---

## 설치 및 설정

### 1️⃣ 필수 소프트웨어 확인
```bash
# Python 버전 확인 (3.7 이상 필요)
python3 --version

# 필수 라이브러리 설치
pip3 install meshio numpy
```

### 2️⃣ 파일 구성 확인
```
mesh_converter_tools/
├── mesh_converter.py      # 핵심 변환 라이브러리
├── easy_convert.py        # 간편 실행 스크립트
├── test_converter.py      # 테스트 스크립트
├── 사용자_가이드.md       # 이 문서
└── converted_meshes/      # 변환된 파일들 저장소 (자동 생성)
```

---

## 사용 방법

### 🚀 방법 1: 초간편 사용 (추천)

1. **프로그램 실행**
   ```bash
   cd mesh_converter_tools
   python3 easy_convert.py
   ```

2. **메뉴 선택**
   - `1`: 단일 파일 변환
   - `2`: 폴더 일괄 변환
   - `3`: 종료

3. **파일 경로 입력**
   - 파일을 터미널에 드래그&드롭
   - 또는 전체 경로 직접 입력

4. **결과 확인**
   - 변환된 파일은 `converted_meshes/` 폴더에 저장
   - FrontISTR 프로젝트 자동 생성 옵션 제공

### 🛠️ 방법 2: Python 코드 직접 사용

```python
from mesh_converter import MeshConverter

# 변환기 생성
converter = MeshConverter()

# 단일 파일 변환
success, output_path, mesh_info = converter.convert_mesh("input_file.nas")

if success:
    print(f"변환 성공: {output_path}")
    print(f"메시 정보: {mesh_info}")
    
    # FrontISTR 프로젝트 설정 생성
    project_dir = converter.create_frontistr_setup(output_path, "my_project")
    print(f"프로젝트 생성: {project_dir}")
```

### 🧪 방법 3: 테스트 실행

```bash
python3 test_converter.py
```

---

## 문제 해결

### ❌ 자주 발생하는 오류들

#### 1. `ModuleNotFoundError: No module named 'meshio'`
**해결법:**
```bash
pip3 install meshio numpy
```

#### 2. `FileNotFoundError: 파일을 찾을 수 없습니다`
**원인:** 파일 경로가 잘못됨
**해결법:**
- 파일이 실제로 존재하는지 확인
- 경로에 한글이나 특수문자가 있으면 피하기
- 절대 경로 사용 권장

#### 3. `지원하지 않는 파일 형식`
**원인:** 현재 지원하지 않는 파일 확장자
**해결법:**
- 지원 형식: `.nas`, `.stl`, `.inp`, `.vtk`
- 다른 형식은 먼저 지원 형식으로 변환 필요

#### 4. `변환은 성공했지만 FrontISTR에서 오류`
**원인:** 메시의 요소 타입이나 그룹 설정 문제
**해결법:**
1. 생성된 `.cnt` 파일에서 다음 수정:
   - `!BOUNDARY`의 노드 번호
   - `!CLOAD`의 노드 번호
   - `!SECTION`의 요소 그룹 이름

### 🔍 로그 파일 확인
변환 과정의 자세한 정보는 `mesh_conversion.log` 파일에서 확인 가능

---

## 고급 활용

### 🎯 자동 생성된 FrontISTR 프로젝트 수정하기

#### 경계조건 수정
```
!BOUNDARY
 1, 1, 3, 0.000000  # 노드 1번을 모든 방향으로 고정
```

**설명:**
- `1`: 노드 번호 (실제 메시의 노드 번호로 수정 필요)
- `1, 3`: X, Y, Z 방향 모두 구속
- `0.000000`: 변위값 (보통 0으로 고정)

#### 하중 조건 수정
```
!CLOAD
 100, 3, -1000.0  # 노드 100번에 Z방향으로 -1000N 하중
```

**설명:**
- `100`: 하중을 가할 노드 번호
- `3`: 방향 (1=X, 2=Y, 3=Z)
- `-1000.0`: 하중 크기 (단위: N)

#### 재료 물성 수정
```
!MATERIAL, NAME=ALUMINUM
!ELASTIC
 70000.0, 0.3  # 탄성계수 70GPa, 포아송비 0.3
!DENSITY
 2.7e-6  # 밀도 2700 kg/m³
```

**일반적인 재료 물성:**
| 재료 | 탄성계수 (MPa) | 포아송비 | 밀도 (kg/m³) |
|------|---------------|----------|--------------|
| 철강 | 210,000 | 0.3 | 7,850 |
| 알루미늄 | 70,000 | 0.3 | 2,700 |
| 구리 | 110,000 | 0.35 | 8,960 |
| 플라스틱 | 3,000 | 0.4 | 1,200 |

### 🔄 배치 처리 스크립트 만들기

```python
import glob
from mesh_converter import MeshConverter

converter = MeshConverter()

# 특정 폴더의 모든 .nas 파일 변환
nas_files = glob.glob("/path/to/meshes/*.nas")

for file_path in nas_files:
    success, output, info = converter.convert_mesh(file_path)
    if success:
        # 자동으로 FrontISTR 프로젝트도 생성
        project_name = Path(file_path).stem
        converter.create_frontistr_setup(output, project_name)
```

---

## 📞 지원 및 문의

### 🆘 도움이 필요할 때
1. `mesh_conversion.log` 파일 확인
2. 오류 메시지 전체 복사
3. 문제가 된 파일과 함께 개발자에게 문의

### 🔗 유용한 리소스
- [FrontISTR 공식 문서](https://www.frontistr.com/document/)
- [meshio 라이브러리 문서](https://github.com/nschloe/meshio)
- [ParaView 다운로드](https://www.paraview.org/download/)

---

**작성일:** 2025-09-23  
**버전:** 1.0  
**작성자:** AI Assistant & 박광진
