#!/usr/bin/env python3
"""
🚀 FrontISTR 해석 핸들러 (수정됨)
utilities와 완전히 동일한 형식 사용
"""

import subprocess
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import shutil

# utilities 임포트
import sys
utilities_dir = Path(__file__).parent.parent / "utilities"
sys.path.append(str(utilities_dir))

try:
    import meshio
    import numpy as np
except ImportError as e:
    logging.error(f"필수 라이브러리가 설치되지 않았습니다: {e}")
    sys.exit(1)

from nlp_engines.enhanced_llm_base import EnhancedLLMBase

logger = logging.getLogger(__name__)


class AnalysisHandler(EnhancedLLMBase):
    """
    FrontISTR 해석 기능 처리 클래스 (완전 통합)
    .msh 파일을 FrontISTR로 해석하고 시각화까지 자동화
    """
    
    def __init__(self, shared_session_dir=None):
        super().__init__()
        
        if shared_session_dir:
            self.current_results_dir = shared_session_dir
        else:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.current_results_dir = Path("../results") / f"session_{timestamp}"
            self.current_results_dir.mkdir(parents=True, exist_ok=True)
        
        self.results_dir = self.current_results_dir.parent
        
        logger.info(f"해석 핸들러 초기화 완료. 출력 디렉토리: {self.current_results_dir}")

    def create_control_file(self, msh_path: Path, project_name: str) -> Path:
        """utilities와 완전히 동일한 제어 파일 생성"""
        cnt_path = self.current_results_dir / f"{project_name}.cnt"
        
        # utilities/mesh_converter.py와 완전히 동일한 형식
        cnt_content = f"""#  FrontISTR 해석 제어 파일 (자동 생성)
#  프로젝트: {project_name}
## Analysis Control
!VERSION
 3
!SOLUTION, TYPE=STATIC
!WRITE,RESULT
!WRITE,VISUAL

## Material Properties
!MATERIAL, NAME=STEEL
!ELASTIC
 210000.0, 0.3
!DENSITY
 7.85e-6

## Element Section
!SECTION, TYPE=SOLID, ETYPE=341, MATERIAL=STEEL
 ALL

## Boundary Conditions (수정 필요)
!BOUNDARY
 1, 1, 3, 0.000000

## Loading (수정 필요)
!CLOAD
 100, 3, -1000.0

## Solver Settings
!SOLVER,METHOD=CG,PRECOND=1,ITERLOG=YES,TIMELOG=YES
 10000, 1
 1.0e-08, 1.0, 0.0

## Post Processing
!VISUAL,method=PSR
!surface_num=1
!surface 1
!output_type=VTK
!END
"""
        
        try:
            with open(cnt_path, 'w', encoding='utf-8') as f:
                f.write(cnt_content)
            print(f"📝 제어 파일 생성 완료: {cnt_path}")
            logger.info(f"제어 파일 생성 완료: {cnt_path}")
        except Exception as e:
            logger.error(f"제어 파일 생성 실패: {e}")
            
        return cnt_path

    def create_hecmw_file(self, msh_path: Path, project_name: str) -> Path:
        """utilities와 완전히 동일한 HEC-MW 파일 생성"""
        hecmw_path = self.current_results_dir / "hecmw_ctrl.dat"
        
        # utilities/mesh_converter.py와 완전히 동일한 형식
        hecmw_content = f"""#
# FrontISTR 제어 파일 (자동 생성)
# 프로젝트: {project_name}
#
!MESH, NAME=fstrMSH, TYPE=HECMW-ENTIRE
 {msh_path.name}
!CONTROL, NAME=fstrCNT
 {project_name}.cnt
!RESULT, NAME=fstrRES, IO=OUT
 {project_name}.res
!RESULT, NAME=vis_out, IO=OUT
 {project_name}_vis
"""
        
        try:
            with open(hecmw_path, 'w', encoding='utf-8') as f:
                f.write(hecmw_content)
            print(f"   ✅ HEC-MW 파일 생성: {hecmw_path}")
            logger.info(f"HEC-MW 파일 생성 완료: {hecmw_path}")
        except Exception as e:
            logger.error(f"HEC-MW 파일 생성 실패: {e}")
            
        return hecmw_path

    def run_frontistr_analysis(self, hecmw_file: Path) -> bool:
        """FrontISTR 해석 실행"""
        try:
            # FrontISTR 실행 파일 경로 찾기
            import os
            frontistr_path = os.getenv('FRONTISTR_PATH')
            if not frontistr_path:
                possible_paths = [
                    "/Users/kwangjinpark/Library/Mobile Documents/com~apple~CloudDocs/0. My Career/1. 실무/2. AI/FrontISTR/build/fistr1/fistr1",
                    "./build/fistr1/fistr1",
                    "../build/fistr1/fistr1",
                    "../../build/fistr1/fistr1",
                    "fistr1"
                ]
                
                for path in possible_paths:
                    if Path(path).exists():
                        frontistr_path = path
                        break
                else:
                    logger.error("FrontISTR 실행 파일 없음")
                    return False
            
            # FrontISTR 실행
            result = subprocess.run(
                [frontistr_path, "-t", "4", "-p", "1", str(hecmw_file.name)],
                cwd=self.current_results_dir,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                print("   ✅ FrontISTR 해석 성공")
                print(f"   📝 실행 결과:\n{result.stdout}")
                if result.stderr:
                    print(f"   ⚠️ 경고/오류:\n{result.stderr}")
                
                # 결과 파일 확인
                result_files = list(self.current_results_dir.glob("*.res.*")) + list(self.current_results_dir.glob("*.pvtu"))
                if result_files:
                    print(f"📊 생성된 결과 파일: {[f.name for f in result_files]}")
                else:
                    print("⚠️ 결과 파일(.res, .pvtu)이 생성되지 않음")
                
                logger.info("FrontISTR 해석 성공")
                return True
            else:
                print(f"   ❌ FrontISTR 해석 실패 (종료 코드: {result.returncode})")
                print(f"   📝 실행 결과:\n{result.stdout}")
                print(f"   ⚠️ 오류:\n{result.stderr}")
                logger.error(f"FrontISTR 해석 실패: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"FrontISTR 실행 중 오류: {e}")
            return False

    def handle_simulate_command(self, analysis: Dict) -> str:
        """FrontISTR 해석 명령 처리"""
        source_file = analysis.get('source_file')
        
        if not source_file:
            return "해석할 메시 파일(.msh)을 지정해주세요."
        
        # .msh 파일 찾기
        if source_file.endswith('.msh'):
            # 세션 폴더에서 찾기
            msh_files = list(self.current_results_dir.glob(f"*{source_file}*"))
            if not msh_files:
                # 변환 폴더들에서 찾기
                conversion_dirs = list(self.results_dir.glob("conversion_*"))
                for conv_dir in sorted(conversion_dirs, reverse=True):
                    msh_files = list(conv_dir.glob(f"*{source_file}*"))
                    if msh_files:
                        # 가장 최근 파일을 현재 세션으로 복사
                        latest_msh = msh_files[0]
                        dest_msh = self.current_results_dir / latest_msh.name
                        shutil.copy2(latest_msh, dest_msh)
                        msh_files = [dest_msh]
                        break
            
            if not msh_files:
                return f"❌ 메시 파일을 찾을 수 없습니다: {source_file}"
            
            msh_path = msh_files[0]
        else:
            return f"❌ .msh 파일이 아닙니다: {source_file}"
        
        # 프로젝트 이름 생성
        project_name = f"{msh_path.stem}_llm_analysis"
        
        print(f"🚀 {project_name} 프로젝트 해석을 시작합니다...")
        
        try:
            # 1. 제어 파일 생성
            cnt_path = self.create_control_file(msh_path, project_name)
            
            # 2. HEC-MW 파일 생성
            hecmw_path = self.create_hecmw_file(msh_path, project_name)
            
            # 3. FrontISTR 실행
            print("⚙️ FrontISTR 해석 실행 중...")
            success = self.run_frontistr_analysis(hecmw_path)
            
            if success:
                return f"✅ FrontISTR 해석 완료: {source_file}"
            else:
                return f"❌ FrontISTR 해석 실패: {source_file}"
                
        except Exception as e:
            logger.error(f"해석 처리 중 오류: {e}")
            return f"❌ 해석 처리 오류: {str(e)}"
