#!/usr/bin/env python3
"""
⚙️ FrontISTR 해석 모듈 (통합 버전)
.msh 파일을 FrontISTR로 해석하고 ParaView로 시각화
auto_analyze.py의 모든 기능을 통합
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple
import logging
import tempfile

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
    
    def handle_simulate_command(self, analysis: Dict) -> str:
        """FrontISTR 해석 명령 처리"""
        source_file = analysis.get('source_file')
        
        if not source_file:
            # .msh 파일 목록 제안
            msh_files = self.list_files('msh')
            if msh_files:
                suggestion = "해석할 .msh 파일을 선택하세요:\n"
                for f in msh_files[:5]:
                    suggestion += f"  • {f}\n"
                return f"해석할 파일명을 지정해주세요.\n\n{suggestion}"
            else:
                return "data 폴더에 해석 가능한 .msh 파일이 없습니다."
        
        # .msh 파일인지 확인
        if not source_file.endswith('.msh'):
            return f"❌ FrontISTR 해석은 .msh 파일만 가능합니다: {source_file}"
        
        # 파일 존재 확인 (results 폴더에서 찾기)
        msh_path = None
        for result_dir in sorted(self.results_dir.glob("conversion_*"), reverse=True):
            test_path = result_dir / source_file
            if test_path.exists():
                msh_path = test_path
                break
        
        if not msh_path:
            return f"❌ results 폴더에서 파일을 찾을 수 없습니다: {source_file}"
        
        try:
            # 프로젝트 이름 생성
            project_name = f"{Path(source_file).stem}_llm_analysis"
            
            # FrontISTR 해석 실행
            success = self.analyze_mesh_file(str(msh_path), project_name)
            
            if success:
                return f"""✅ FrontISTR 해석 완료!
📁 프로젝트: {project_name}
📊 결과 파일:
  • {project_name}.res.0.0 (초기 상태)
  • {project_name}.res.0.1 (최종 상태)
  • {project_name}_vis_psf.0001.pvtu (시각화)
  
🎨 ParaView로 시각화를 확인하세요!"""
            else:
                return f"❌ FrontISTR 해석 실패: {source_file}"
                
        except Exception as e:
            return f"❌ 해석 중 오류: {str(e)}"
    
    def analyze_mesh_file(self, msh_file_path: str, project_name: str = None) -> bool:
        """
        .msh 파일을 FrontISTR로 해석하고 ParaView로 시각화
        
        Args:
            msh_file_path: .msh 파일 경로
            project_name: 프로젝트 이름 (선택사항)
        
        Returns:
            성공 여부
        """
        
        # 파일 경로 검증
        msh_path = Path(msh_file_path)
        if not msh_path.exists():
            logger.error(f"파일을 찾을 수 없습니다: {msh_file_path}")
            return False
        
        if not msh_path.suffix == '.msh':
            logger.error(f".msh 파일이 아닙니다: {msh_file_path}")
            return False
        
        # 프로젝트 이름 설정
        if project_name is None:
            project_name = msh_path.stem
        
        print(f"🚀 {project_name} 프로젝트 해석을 시작합니다...")
        
        # 1. 메시 파일 정보 추출
        print("📊 메시 파일 정보 분석 중...")
        mesh_info = self.analyze_mesh_structure(msh_path)
        print(f"   - 노드 수: {mesh_info['nodes']}")
        print(f"   - 요소 수: {mesh_info['elements']}")
        print(f"   - 요소 그룹: {mesh_info['element_groups']}")
        print(f"   - 재료: {mesh_info['materials']}")
        
        # 2. 제어 파일 생성
        print("📝 제어 파일 생성 중...")
        cnt_file = self.create_control_file(msh_path, project_name, mesh_info)
        hecmw_file = self.create_hecmw_file(msh_path, project_name)
        
        # 3. FrontISTR 해석 실행
        print("⚙️ FrontISTR 해석 실행 중...")
        success = self.run_frontistr_analysis(hecmw_file)
        
        if not success:
            print("❌ FrontISTR 해석 실패")
            return False
        
        # 4. ParaView 시각화
        print("🎨 ParaView 시각화 실행 중...")
        # 시각화 파일 찾기 (현재 결과 디렉토리에서)
        visualize_file = self.current_results_dir / f"{project_name}_vis_psf.0001.pvtu"
        if not visualize_file.exists():
            # 이전 결과 디렉토리에서도 찾아보기
            for result_dir in sorted(self.results_dir.glob("analysis_*"), reverse=True):
                test_path = result_dir / f"{project_name}_vis_psf.0001.pvtu"
                if test_path.exists():
                    visualize_file = test_path
                    break
        if visualize_file.exists():
            self.run_paraview(visualize_file)
            print("✅ 해석 및 시각화 완료!")
            return True
        else:
            print("❌ 시각화 파일을 찾을 수 없습니다.")
            return False

    def analyze_mesh_structure(self, msh_path: Path) -> Dict:
        """메시 파일 구조 분석"""
        info = {
            'nodes': 0,
            'elements': 0,
            'element_groups': [],
            'materials': []
        }
        
        try:
            with open(msh_path, 'r') as f:
                for line in f:
                    if line.startswith('!NODE'):
                        continue
                    elif line.startswith('!ELEMENT'):
                        info['elements'] += 1
                        if 'EGRP=' in line:
                            egrp = line.split('EGRP=')[1].split(',')[0]
                            if egrp not in info['element_groups']:
                                info['element_groups'].append(egrp)
                    elif line.startswith('!MATERIAL'):
                        if 'NAME=' in line:
                            mat_name = line.split('NAME=')[1].split(',')[0]
                            info['materials'].append(mat_name)
                    elif line.strip() and not line.startswith('!'):
                        if ',' in line and not line.startswith(' '):
                            info['nodes'] += 1
        except Exception as e:
            logger.error(f"메시 구조 분석 실패: {e}")
            
        return info

    def analyze_node_coordinates(self, msh_path: Path) -> Dict:
        """
        메시 파일의 노드 좌표를 분석하여 경계조건과 하중 조건을 자동 결정
        
        Returns:
            분석 결과 딕셔너리
        """
        coordinates = []
        
        try:
            with open(msh_path, 'r') as f:
                for line in f:
                    if line.strip() and not line.startswith('!'):
                        parts = line.strip().split(',')
                        if len(parts) >= 4:
                            try:
                                node_id = int(parts[0])
                                x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                                coordinates.append((node_id, x, y, z))
                            except ValueError:
                                continue
        except Exception as e:
            logger.error(f"노드 좌표 분석 실패: {e}")
            return {}
        
        if not coordinates:
            return {}
        
        # 좌표 통계
        xs = [coord[1] for coord in coordinates]
        ys = [coord[2] for coord in coordinates]
        zs = [coord[3] for coord in coordinates]
        
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)
        z_min, z_max = min(zs), max(zs)
        
        x_range = x_max - x_min
        y_range = y_max - y_min
        z_range = z_max - z_min
        
        # 차원 판정
        tolerance = 1e-6
        dimensions = []
        if x_range > tolerance: dimensions.append('X')
        if y_range > tolerance: dimensions.append('Y')
        if z_range > tolerance: dimensions.append('Z')
        
        # 2D/3D 판정
        is_2d = len(dimensions) <= 2
        
        # 주요 방향 결정
        ranges = {'X': x_range, 'Y': y_range, 'Z': z_range}
        primary_direction = max(ranges, key=ranges.get)
        
        # 경계 노드 찾기
        bottom_nodes = []
        top_nodes = []
        
        if primary_direction == 'Z':
            bottom_nodes = [coord[0] for coord in coordinates if abs(coord[3] - z_min) < tolerance]
            top_nodes = [coord[0] for coord in coordinates if abs(coord[3] - z_max) < tolerance]
        elif primary_direction == 'Y':
            bottom_nodes = [coord[0] for coord in coordinates if abs(coord[2] - y_min) < tolerance]
            top_nodes = [coord[0] for coord in coordinates if abs(coord[2] - y_max) < tolerance]
        else:  # X
            bottom_nodes = [coord[0] for coord in coordinates if abs(coord[1] - x_min) < tolerance]
            top_nodes = [coord[0] for coord in coordinates if abs(coord[1] - x_max) < tolerance]
        
        # 대표 크기 계산
        if is_2d:
            size = max(x_range, y_range) * 1000  # mm 단위
            area = x_range * y_range
            representative_size = (area ** 0.5) * 1000
        else:
            volume = x_range * y_range * z_range
            representative_size = (volume ** (1/3)) * 1000
        
        return {
            'coordinates': coordinates,
            'bounds': {
                'x': (x_min, x_max),
                'y': (y_min, y_max),
                'z': (z_min, z_max)
            },
            'dimensions': dimensions,
            'is_2d': is_2d,
            'primary_direction': primary_direction,
            'bottom_nodes': bottom_nodes[:5],  # 최대 5개
            'top_nodes': top_nodes[:5],        # 최대 5개
            'representative_size': representative_size,
            'ranges': ranges
        }

    def create_control_file(self, msh_path: Path, project_name: str, mesh_info: Dict) -> Path:
        """FrontISTR 제어 파일(.cnt) 생성"""
        cnt_path = self.current_results_dir / f"{project_name}.cnt"
        
        # 노드 좌표 분석
        coord_info = self.analyze_node_coordinates(msh_path)
        
        if not coord_info:
            # 기본 설정 사용
            content = f"""!MESH, NAME=part, TYPE=HECMW-ENTIRE
{msh_path.name}

!MATERIAL, NAME=Aluminum
!ELASTIC
70000.0, 0.33

!ANALYSIS
!TYPE, TYPE=STATIC
!SOLVE, METHOD=CG, PRECOND=1
!WRITE, VISUAL
"""
        else:
            # 분석 결과 기반 제어 파일 생성
            is_2d = coord_info['is_2d']
            primary_dir = coord_info['primary_direction']
            size = coord_info['representative_size']
            bottom_nodes = coord_info['bottom_nodes']
            top_nodes = coord_info['top_nodes']
            
            # 2D/3D에 따른 설정
            if is_2d:
                print(f"⚠️ 2D 메시 감지 (높이 {coord_info['ranges']['Z']*1000:.6f}mm)")
                print(f"   X×Y 크기: {coord_info['ranges']['X']*1000:.3f}mm × {coord_info['ranges']['Y']*1000:.3f}mm")
                print(f"   면적 기반 크기: {size:.3f}mm")
                print(f"   하중 방향: {primary_dir}축")
                
                # 2D용 하중 (더 작게)
                load_value = -2.0
                distributed_load = -10.0
            else:
                print(f"🔷 3D 메시 감지")
                print(f"   크기: {coord_info['ranges']['X']*1000:.1f} × {coord_info['ranges']['Y']*1000:.1f} × {coord_info['ranges']['Z']*1000:.1f} mm")
                print(f"   부피 기반 크기: {size:.1f}mm")
                print(f"   하중 방향: {primary_dir}축")
                
                # 3D용 하중
                load_value = -100.0
                distributed_load = -500.0
            
            content = f"""!MESH, NAME=part, TYPE=HECMW-ENTIRE
{msh_path.name}

!MATERIAL, NAME=Aluminum
!ELASTIC
70000.0, 0.33

!SECTION, TYPE=SOLID, EGRP=converted_0, MATERIAL=Aluminum

!BOUNDARY
"""
            
            # 경계 조건 (하단 고정)
            for node in bottom_nodes:
                if primary_dir == 'Z':
                    content += f"{node}, 1, 3, 0.0\n"  # XYZ 고정
                elif primary_dir == 'Y':
                    content += f"{node}, 1, 2, 0.0\n"  # XY 고정
                else:  # X
                    content += f"{node}, 2, 3, 0.0\n"  # YZ 고정
            
            content += "\n!LOAD\n"
            
            # 하중 조건 (상단 하중)
            load_per_node = distributed_load / len(top_nodes) if top_nodes else load_value
            for node in top_nodes:
                if primary_dir == 'Z':
                    content += f"{node}, 3, {load_per_node}\n"
                elif primary_dir == 'Y':
                    content += f"{node}, 2, {load_per_node}\n" 
                else:  # X
                    content += f"{node}, 1, {load_per_node}\n"
            
            content += f"""
!ANALYSIS
!TYPE, TYPE=STATIC
!SOLVE, METHOD=CG, PRECOND=1, ITERATIONS=1000
!WRITE, VISUAL, FREQUENCY=1

"""
            
            print(f"📝 제어 파일 생성 완료: {cnt_path}")
            print(f"   - 메시 타입: {'2D 평면 메시' if is_2d else '3D 볼륨 메시'}")
            print(f"   - 대표 크기: {size:.1f}mm")
            print(f"   - 하단 고정 노드: {bottom_nodes}")
            print(f"   - 상단 하중 노드: {top_nodes}")
            print(f"   - 하중 크기: {load_value}N")
            print(f"   - 하중 방향: {primary_dir}축")
            print(f"   - 하중 분산: {distributed_load}N을 {len(top_nodes)}개 노드에 분산 ({'2D 평면 메시' if is_2d else '3D 볼륨 메시'})")
        
        try:
            with open(cnt_path, 'w') as f:
                f.write(content)
            logger.info(f"제어 파일 생성 완료: {cnt_path}")
        except Exception as e:
            logger.error(f"제어 파일 생성 실패: {e}")
            
        return cnt_path

    def create_hecmw_file(self, msh_path: Path, project_name: str) -> Path:
        """HEC-MW 설정 파일 생성"""
        hecmw_path = self.current_results_dir / "hecmw_ctrl.dat"
        
        # utilities에서 참고한 정확한 HEC-MW 형식 (끝에 개행 추가)
        content = f"""#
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
                f.write(content)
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
                # 기본 경로들 시도
                possible_paths = [
                    "/Users/kwangjinpark/Library/Mobile Documents/com~apple~CloudDocs/0. My Career/1. 실무/2. AI/FrontISTR/build/fistr1/fistr1",
                    "./build/fistr1/fistr1",
                    "../build/fistr1/fistr1",
                    "../../build/fistr1/fistr1",
                    "fistr1"  # PATH에서 찾기
                ]
                
                for path in possible_paths:
                    if os.path.exists(path) and os.access(path, os.X_OK):
                        frontistr_path = path
                        break
                
                if not frontistr_path:
                    print("   ❌ FrontISTR 실행 파일을 찾을 수 없습니다")
                    logger.error("FrontISTR 실행 파일 없음")
                    return False
            
            # .msh 파일이 이미 세션 폴더에 있으므로 복사 불필요
            
            # FrontISTR 실행 (현재 결과 디렉토리에서)
            result = subprocess.run(
                [frontistr_path, "-t", "4", "-p", "1", str(hecmw_file.name)],  # 4 스레드, 1 프로세스
                cwd=self.current_results_dir,  # 현재 결과 디렉토리에서 실행
                capture_output=True,
                text=True,
                timeout=300  # 5분 타임아웃
            )
            
            if result.returncode == 0:
                print("   ✅ FrontISTR 해석 성공")
                print(f"   📝 실행 결과:\n{result.stdout}")
                if result.stderr:
                    print(f"   ⚠️ 경고/오류:\n{result.stderr}")
                logger.info("FrontISTR 해석 성공")
                return True
            else:
                print(f"   ❌ FrontISTR 해석 실패 (코드: {result.returncode})")
                logger.error(f"FrontISTR 해석 실패: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print("   ⏰ FrontISTR 해석 타임아웃")
            logger.error("FrontISTR 해석 타임아웃")
            return False
        except FileNotFoundError:
            print("   ❌ FrontISTR 실행 파일을 찾을 수 없습니다")
            logger.error("FrontISTR 실행 파일 없음")
            return False
        except Exception as e:
            print(f"   ❌ FrontISTR 해석 오류: {e}")
            logger.error(f"FrontISTR 해석 오류: {e}")
            return False

    def run_paraview(self, pvtu_file: Path) -> bool:
        """ParaView 실행"""
        try:
            subprocess.run(
                ["open", str(pvtu_file)],
                timeout=10
            )
            print(f"   ✅ ParaView 실행: {pvtu_file}")
            logger.info(f"ParaView 실행: {pvtu_file}")
            return True
        except Exception as e:
            print(f"   ❌ ParaView 실행 실패: {e}")
            logger.error(f"ParaView 실행 실패: {e}")
            return False

    def handle_mesh_analysis_command(self, analysis: Dict) -> str:
        """메시 분석 명령 처리 (구조 분석만)"""
        source_file = analysis.get('source_file')
        
        if not source_file or not source_file.endswith('.msh'):
            return "❌ .msh 파일을 지정해주세요."
        
        # 파일 존재 확인 (results 폴더에서 찾기)
        msh_path = None
        for result_dir in sorted(self.results_dir.glob("conversion_*"), reverse=True):
            test_path = result_dir / source_file
            if test_path.exists():
                msh_path = test_path
                break
        
        if not msh_path:
            return f"❌ results 폴더에서 파일을 찾을 수 없습니다: {source_file}"
        
        try:
            mesh_info = self.analyze_mesh_structure(msh_path)
            coord_info = self.analyze_node_coordinates(msh_path)
            
            result = f"""📊 메시 분석 결과: {source_file}

🔢 기본 정보:
  • 노드 수: {mesh_info['nodes']:,}개
  • 요소 수: {mesh_info['elements']:,}개
  • 요소 그룹: {mesh_info['element_groups']}
  • 재료: {mesh_info['materials']}

📐 기하 정보:"""
            
            if coord_info:
                result += f"""
  • 차원: {'2D' if coord_info['is_2d'] else '3D'}
  • 주방향: {coord_info['primary_direction']}축
  • 크기: {coord_info['representative_size']:.1f}mm
  • 경계 노드: {len(coord_info['bottom_nodes'])}개 (하단), {len(coord_info['top_nodes'])}개 (상단)"""
            
            return result
            
        except Exception as e:
            return f"❌ 메시 분석 중 오류: {str(e)}"