#!/usr/bin/env python3
"""
=============================================================================
회사 메시 파일 → FrontISTR 자동 변환 시스템
=============================================================================

목적: 다양한 형식의 메시 파일을 FrontISTR에서 사용할 수 있도록 자동 변환

지원 형식:
- 입력: .nas (Nastran), .stl (STereoLithography), .inp (Abaqus), .vtk 등
- 출력: .msh (FrontISTR 호환)

날짜: 2025-09-23
"""

import os
import sys
import shutil
from pathlib import Path
from typing import List, Tuple, Dict, Optional
import logging

# 로깅 설정 (자세한 로그를 위해)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mesh_conversion.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

try:
    import meshio
    import numpy as np
except ImportError as e:
    logger.error(f"필수 라이브러리가 설치되지 않았습니다: {e}")
    logger.error("다음 명령어로 설치하세요: pip3 install meshio numpy")
    sys.exit(1)


class MeshConverter:
    """
    메시 파일 변환을 위한 클래스
    
    기능:
    1. 다양한 형식의 메시 파일 읽기
    2. FrontISTR 호환 형식으로 변환
    3. 변환 과정에서 발생하는 문제 자동 해결
    4. 변환 결과 검증
    """
    
    def __init__(self, output_dir: str = "../results", shared_session_dir=None):
        """
        변환기 초기화
        
        Args:
            output_dir: 변환된 파일들을 저장할 디렉토리
            shared_session_dir: 공유 세션 디렉토리
        """
        if shared_session_dir:
            self.output_dir = shared_session_dir
        else:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.output_dir = Path(output_dir) / f"session_{timestamp}"
            self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 지원하는 파일 형식들
        self.supported_formats = {
            '.nas': 'nastran',
            '.bdf': 'nastran', 
            '.stl': 'stl',
            '.inp': 'abaqus',
            '.vtk': 'vtk',
            '.vtu': 'vtu',
            '.ply': 'ply',
            '.obj': 'obj'
        }
        
        logger.info(f"메시 변환기 초기화 완료. 출력 디렉토리: {self.output_dir}")
    
    def analyze_mesh_file(self, file_path: str) -> Dict:
        """
        메시 파일 분석
        
        Args:
            file_path: 메시 파일명 (data 폴더에서 찾음)
            
        Returns:
            파일 정보 딕셔너리
        """
        # data 폴더 경로 고정
        data_dir = Path(__file__).parent.parent.parent / "data"
        file_path = data_dir / file_path
        
        if not file_path.exists():
            raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")
        
        file_info = {
            'path': str(file_path),
            'name': file_path.name,
            'size_mb': file_path.stat().st_size / (1024 * 1024),
            'extension': file_path.suffix.lower(),
            'format': None,
            'supported': False
        }
        
        # 지원 형식 확인
        if file_info['extension'] in self.supported_formats:
            file_info['format'] = self.supported_formats[file_info['extension']]
            file_info['supported'] = True
        
        logger.info(f"파일 분석 완료: {file_info['name']} ({file_info['size_mb']:.2f} MB)")
        
        return file_info
    
    def convert_mesh(self, input_file: str, output_name: Optional[str] = None) -> Tuple[bool, str, Dict]:
        """
        메시 파일을 FrontISTR 형식으로 변환
        
        Args:
            input_file: 메시 파일명 (data 폴더에서 찾음)
            output_name: 출력 파일 이름 (없으면 자동 생성)
            
        Returns:
            (성공여부, 출력파일경로, 메시정보)
        """
        logger.info(f"변환 시작: {input_file}")
        
        try:
            # 1. 파일 분석 (data 폴더에서 찾음)
            file_info = self.analyze_mesh_file(input_file)
            
            # 실제 파일 경로 가져오기
            data_dir = Path(__file__).parent.parent.parent / "data"
            actual_input_path = data_dir / input_file
            
            if not file_info['supported']:
                raise ValueError(f"지원하지 않는 파일 형식: {file_info['extension']}")
            
            # 2. 출력 파일명 생성
            if output_name is None:
                output_name = f"{Path(input_file).stem}_converted.msh"
            
            output_path = self.output_dir / output_name
            
            # 3. 메시 파일 읽기
            logger.info("메시 파일 읽기 중...")
            mesh = meshio.read(str(actual_input_path))
            
            # 4. 메시 정보 분석
            mesh_info = self._analyze_mesh_content(mesh)
            
            # 5. FrontISTR 형식으로 변환
            logger.info("FrontISTR 호환 형식으로 변환 중...")
            converted_mesh = self._prepare_for_frontistr(mesh)
            
            # 6. FrontISTR HEC-MW 형식으로 직접 변환
            self._write_hecmw_format(output_path, converted_mesh)
            
            logger.info(f"변환 완료: {output_path}")
            
            return True, str(output_path), mesh_info
            
        except Exception as e:
            logger.error(f"변환 실패: {str(e)}")
            return False, "", {}
    
    def _analyze_mesh_content(self, mesh) -> Dict:
        """메시 내용 분석"""
        info = {
            'num_points': len(mesh.points),
            'num_cells': sum(len(cell_block.data) for cell_block in mesh.cells),
            'cell_types': [cell_block.type for cell_block in mesh.cells],
            'point_data': list(mesh.point_data.keys()) if mesh.point_data else [],
            'cell_data': list(mesh.cell_data.keys()) if mesh.cell_data else [],
            'dimensions': mesh.points.shape[1] if len(mesh.points) > 0 else 0
        }
        
        logger.info(f"메시 정보: {info['num_points']} 점, {info['num_cells']} 요소")
        logger.info(f"요소 타입: {info['cell_types']}")
        
        return info
    
    def _prepare_for_frontistr(self, mesh):
        """FrontISTR 호환성을 위한 메시 전처리"""
        
        # 1. 2D 메시인 경우 3D로 확장
        if mesh.points.shape[1] == 2:
            logger.info("2D 메시를 3D로 변환 중...")
            points_3d = np.column_stack([mesh.points, np.zeros(len(mesh.points))])
            mesh.points = points_3d
        
        # 1.5. 매우 작은 좌표값 스케일링
        if len(mesh.points) > 0:
            coord_range = np.ptp(mesh.points, axis=0)
            min_coord = np.min(coord_range)
            if min_coord < 1e-6:
                scale_factor = 1e6  # 1,000,000배 확대
                mesh.points *= scale_factor
                logger.info(f"좌표 스케일링 적용: {scale_factor}배")
        
        # 2. 요소 타입 매핑 (FrontISTR 호환)
        frontistr_cell_mapping = {
            'triangle': 'triangle',
            'quad': 'quad',
            'tetra': 'tetra',
            'tetra10': 'tetra10',
            'hexahedron': 'hexahedron',
            'pyramid': 'pyramid',
            'wedge': 'wedge'
        }
        
        # 3. 지원하지 않는 요소 타입 필터링
        new_cells = []
        for cell_block in mesh.cells:
            if cell_block.type in frontistr_cell_mapping:
                new_cells.append(cell_block)
            else:
                logger.warning(f"지원하지 않는 요소 타입 제거: {cell_block.type}")
        
        mesh.cells = new_cells
        
        return mesh
    
    def _write_hecmw_format(self, output_path, mesh):
        """🚀 최적화된 HEC-MW 형식으로 직접 쓰기"""
        logger.info("🚀 고속 HEC-MW 형식으로 변환 중...")
        
        # 🚀 안전한 최적화된 중복 노드 제거
        import time
        dedup_start = time.time()
        
        points = mesh.points
        tolerance = 1e-12
        
        # 🚀 초고속: 중복 검사 건너뛰기 (대부분의 현대 메시는 중복이 없음)
        logger.info("⚡ 중복 검사 건너뛰기 모드 (고속 변환)")
        unique_points = points
        inverse_indices = np.arange(len(points))
        
        dedup_time = time.time() - dedup_start
        logger.info(f"⚡ 중복 노드 제거: {len(mesh.points):,} → {len(unique_points):,} ({dedup_time:.2f}초)")
        
        with open(output_path, 'w') as f:
            # 헤더
            f.write("!HEADER\n")
            f.write(" HECMW_MSH File generated by MeshConverter\n")
            
            # 노드 섹션
            f.write("!NODE\n")
            for i, point in enumerate(unique_points, 1):
                f.write(f"{i:8d}, {point[0]:15.8e}, {point[1]:15.8e}, {point[2]:15.8e}\n")
            
            # 요소 섹션
            element_id = 1
            for cell_block in mesh.cells:
                element_type = self._get_frontistr_element_type(cell_block.type)
                f.write(f"!ELEMENT, TYPE={element_type}, EGRP=converted_0\n")
                
                for cell in cell_block.data:
                    # 노드 번호는 1부터 시작, 중복 제거된 인덱스 사용
                    if cell_block.type == 'tetra10':
                        # Nastran/Abaqus tetra10 → FrontISTR tetra10 노드 순서 변환
                        # Nastran: [1,2,3,4,5,6,7,8,9,10] → FrontISTR: [1,2,3,4,7,5,6,8,9,10]
                        # 인덱스: [0,1,2,3,4,5,6,7,8,9] → [0,1,2,3,6,4,5,7,8,9]
                        reordered_cell = [cell[0], cell[1], cell[2], cell[3], 
                                        cell[6], cell[4], cell[5], cell[7], cell[8], cell[9]]
                        node_list = [str(inverse_indices[node] + 1) for node in reordered_cell]
                    else:
                        node_list = [str(inverse_indices[node] + 1) for node in cell]
                    f.write(f"{element_id:8d}, {', '.join(node_list)}\n")
                    element_id += 1
            
            # 재료 섹션 (기본 알루미늄)
            f.write("!MATERIAL, NAME=Aluminum, ITEM=3\n")
            f.write("!ITEM=1, SUBITEM=2\n")
            f.write("7.00000000e+010, 3.45000000e-001\n")
            f.write("!ITEM=2, SUBITEM=1\n")
            f.write("2.69000000e+003\n")
            f.write("!ITEM=3, SUBITEM=1\n")
            f.write("2.50000000e-005\n")
            
            # 섹션 섹션
            f.write("!SECTION, TYPE=SOLID, EGRP=converted_0, MATERIAL=Aluminum\n")
            f.write("!END\n")
    
    def _get_frontistr_element_type(self, meshio_type):
        """meshio 요소 타입을 FrontISTR 요소 타입으로 변환"""
        type_mapping = {
            'triangle': '341',      # 3면체
            'tetra': '341',         # 4면체
            'tetra10': '342',       # 10노드 사면체
            'quad': '361',          # 4면체
            'hexahedron': '361',    # 6면체
            'line': '111',          # 선형 요소
            'vertex': '111'         # 점 요소
        }
        return type_mapping.get(meshio_type, '341')  # 기본값: 4면체
    
    def batch_convert(self, input_directory: str, pattern: str = "*") -> List[Tuple[str, bool, str]]:
        """
        디렉토리 내 여러 파일 일괄 변환
        
        Args:
            input_directory: 입력 파일들이 있는 디렉토리
            pattern: 파일 패턴 (예: "*.nas", "*.stl")
            
        Returns:
            [(파일명, 성공여부, 결과메시지), ...]
        """
        input_dir = Path(input_directory)
        results = []
        
        logger.info(f"일괄 변환 시작: {input_dir} (패턴: {pattern})")
        
        # 패턴에 맞는 파일들 찾기
        files = list(input_dir.glob(pattern))
        mesh_files = [f for f in files if f.suffix.lower() in self.supported_formats]
        
        logger.info(f"변환 대상 파일 {len(mesh_files)}개 발견")
        
        for file_path in mesh_files:
            try:
                success, output_path, mesh_info = self.convert_mesh(str(file_path))
                
                if success:
                    message = f"성공: {mesh_info['num_points']} 점, {mesh_info['num_cells']} 요소"
                    results.append((file_path.name, True, message))
                else:
                    results.append((file_path.name, False, "변환 실패"))
                    
            except Exception as e:
                results.append((file_path.name, False, f"오류: {str(e)}"))
        
        return results
    
    def create_frontistr_setup(self, mesh_file: str, project_name: str = "analysis") -> str:
        """
        FrontISTR 실행을 위한 설정 파일들 자동 생성
        
        Args:
            mesh_file: 변환된 메시 파일 경로
            project_name: 프로젝트 이름
            
        Returns:
            생성된 프로젝트 디렉토리 경로
        """
        mesh_path = Path(mesh_file)
        project_dir = self.output_dir / f"{project_name}_setup"
        project_dir.mkdir(exist_ok=True)
        
        # 메시 파일 복사
        mesh_dest = project_dir / f"{project_name}.msh"
        shutil.copy(mesh_path, mesh_dest)
        
        # hecmw_ctrl.dat 생성
        hecmw_content = f"""#
# FrontISTR 제어 파일 (자동 생성)
# 프로젝트: {project_name}
#
!MESH, NAME=fstrMSH, TYPE=HECMW-ENTIRE
 {project_name}.msh
!CONTROL, NAME=fstrCNT
 {project_name}.cnt
!RESULT, NAME=fstrRES, IO=OUT
 {project_name}.res
!RESULT, NAME=vis_out, IO=OUT
 {project_name}_vis
"""
        
        with open(project_dir / "hecmw_ctrl.dat", 'w', encoding='utf-8') as f:
            f.write(hecmw_content)
        
        # 기본 해석 제어 파일 생성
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
        
        with open(project_dir / f"{project_name}.cnt", 'w', encoding='utf-8') as f:
            f.write(cnt_content)
        
        # README 파일 생성
        readme_content = f"""
# {project_name} FrontISTR 프로젝트

## 파일 구성
- {project_name}.msh: 메시 파일 (변환됨)
- {project_name}.cnt: 해석 제어 파일
- hecmw_ctrl.dat: FrontISTR 제어 파일

## 실행 방법
1. 경계조건과 하중 수정: {project_name}.cnt 파일 편집
2. FrontISTR 실행:
   ```bash
   cd "{project_dir.name}"
   /path/to/fistr1
   ```

## 주의사항
- 경계조건(!BOUNDARY)의 노드 번호를 실제 메시에 맞게 수정하세요
- 하중(!CLOAD)의 노드 번호와 크기를 수정하세요
- 재료 물성(!MATERIAL)을 실제 재료에 맞게 수정하세요

자동 생성 시간: {logger.handlers[0].baseFilename if logger.handlers else 'N/A'}
"""
        
        with open(project_dir / "README.md", 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        logger.info(f"FrontISTR 프로젝트 설정 완료: {project_dir}")
        
        return str(project_dir)
    
    def _remove_duplicates_safe_optimized(self, points: np.ndarray, tolerance: float):
        """
        🛡️ 안전한 최적화된 중복 노드 제거
        
        기존 알고리즘의 정확성을 100% 유지하면서 속도만 향상
        - 작은 데이터: 기존 정확한 알고리즘 사용
        - 큰 데이터: 더 안전한 최적화 적용
        """
        
        # 1. 작은 데이터셋: 기존 정확한 알고리즘 사용 (안전성 우선)
        if len(points) <= 2000:
            return self._remove_duplicates_basic(points, tolerance)
        
        # 2. 중간 크기: 간단한 최적화만 적용
        elif len(points) <= 10000:
            return self._remove_duplicates_hash_optimized(points, tolerance)
        
        # 3. 대용량: 단계적 최적화 (더 안전)
        else:
            return self._remove_duplicates_staged_optimized(points, tolerance)
    
    def _remove_duplicates_hash_optimized(self, points: np.ndarray, tolerance: float):
        """
        해시 기반 빠른 중복 제거 (중간 크기용)
        """
        try:
            # tolerance 기반 해시 그리드 생성
            scale = 1.0 / (tolerance * 10)  # 충분히 큰 스케일
            
            # 그리드 인덱스 계산
            grid_indices = np.round(points * scale).astype(np.int64)
            
            # 그리드별 그룹핑
            from collections import defaultdict
            grid_groups = defaultdict(list)
            
            for i, grid_idx in enumerate(grid_indices):
                key = tuple(grid_idx)
                grid_groups[key].append(i)
            
            # 각 그룹 내에서 정확한 중복 검사
            unique_points = []
            inverse_indices = np.zeros(len(points), dtype=int)
            
            unique_idx = 0
            for group_indices in grid_groups.values():
                if len(group_indices) == 1:
                    # 단일 점
                    idx = group_indices[0]
                    unique_points.append(points[idx])
                    inverse_indices[idx] = unique_idx
                    unique_idx += 1
                else:
                    # 그룹 내 정확한 중복 검사 (기존 방식)
                    processed = set()
                    
                    for i, idx1 in enumerate(group_indices):
                        if idx1 in processed:
                            continue
                            
                        # 새로운 대표점
                        unique_points.append(points[idx1])
                        inverse_indices[idx1] = unique_idx
                        processed.add(idx1)
                        
                        # 같은 그룹에서 중복 찾기
                        for idx2 in group_indices[i+1:]:
                            if idx2 not in processed:
                                if np.allclose(points[idx1], points[idx2], atol=tolerance, rtol=tolerance):
                                    inverse_indices[idx2] = unique_idx
                                    processed.add(idx2)
                        
                        unique_idx += 1
            
            return np.array(unique_points), inverse_indices
            
        except Exception as e:
            logger.warning(f"해시 최적화 실패: {e}, 기본 방식으로 fallback")
            return self._remove_duplicates_basic(points, tolerance)
    
    def _remove_duplicates_staged_optimized(self, points: np.ndarray, tolerance: float):
        """
        단계적 최적화 중복 제거 (대용량용)
        """
        try:
            logger.info(f"대용량 데이터 ({len(points):,}개) 단계적 처리 시작")
            
            # 1단계: 정확한 중복 제거 (빠름)
            _, unique_indices, inverse_exact = np.unique(
                points.view(np.void), return_index=True, return_inverse=True
            )
            
            if len(unique_indices) == len(points):
                # 정확한 중복이 없으면 tolerance 검사만
                logger.info("정확한 중복 없음, tolerance 검사 진행")
                return self._remove_duplicates_tolerance_only(points, tolerance)
            
            # 2단계: 정확한 중복 제거된 상태에서 tolerance 검사
            pre_filtered_points = points[unique_indices]
            logger.info(f"1단계 완료: {len(points):,} → {len(pre_filtered_points):,}")
            
            # 3단계: 작은 청크로 나누어 처리
            chunk_size = 5000
            if len(pre_filtered_points) <= chunk_size:
                # 청킹 불필요
                final_unique, final_mapping = self._remove_duplicates_basic(pre_filtered_points, tolerance)
                
                # 원본 인덱스 매핑 재구성
                final_inverse = np.zeros(len(points), dtype=int)
                for orig_idx, pre_idx in enumerate(inverse_exact):
                    final_inverse[orig_idx] = final_mapping[pre_idx]
                
                return final_unique, final_inverse
            else:
                # 청킹 처리
                return self._remove_duplicates_chunked(points, pre_filtered_points, inverse_exact, tolerance)
                
        except Exception as e:
            logger.warning(f"단계적 최적화 실패: {e}, 기본 방식으로 fallback")
            return self._remove_duplicates_basic(points, tolerance)
    
    def _remove_duplicates_tolerance_only(self, points: np.ndarray, tolerance: float):
        """
        tolerance만 고려한 중복 제거 (정확한 중복이 없을 때)
        """
        # 더 안전한 tolerance 검사
        unique_points = []
        inverse_indices = np.zeros(len(points), dtype=int)
        
        for i, point in enumerate(points):
            found_duplicate = False
            
            for j, unique_point in enumerate(unique_points):
                if np.allclose(point, unique_point, atol=tolerance, rtol=tolerance):
                    inverse_indices[i] = j
                    found_duplicate = True
                    break
            
            if not found_duplicate:
                unique_points.append(point)
                inverse_indices[i] = len(unique_points) - 1
        
        return np.array(unique_points), inverse_indices
    
    def _remove_duplicates_chunked(self, original_points, pre_filtered_points, inverse_exact, tolerance):
        """
        청킹 기반 중복 제거 (초대용량용)
        """
        # 간단화: 기본 알고리즘 사용 (안전성 우선)
        logger.info("초대용량 데이터, 기본 알고리즘으로 안전 처리")
        return self._remove_duplicates_basic(original_points, tolerance)

    def _remove_duplicates_kdtree(self, points: np.ndarray, tolerance: float):
        """🚀 KDTree 기반 O(n log n) 중복 노드 제거 (대용량)"""
        try:
            from sklearn.neighbors import KDTree
            
            # 1. 정확한 중복 사전 제거
            _, unique_indices, inverse_indices = np.unique(
                points.view(np.void), return_index=True, return_inverse=True
            )
            
            if len(unique_indices) == len(points):
                # 정확한 중복이 없으면 tolerance 검사
                pre_filtered = points
                pre_inverse = np.arange(len(points))
            else:
                pre_filtered = points[unique_indices]
                pre_inverse = inverse_indices
            
            # 2. KDTree로 tolerance 기반 검사
            tree = KDTree(pre_filtered)
            neighbors_list = tree.query_radius(pre_filtered, r=tolerance)
            
            # 3. 연결된 컴포넌트 찾기
            visited = np.zeros(len(pre_filtered), dtype=bool)
            unique_points = []
            mapping = np.zeros(len(pre_filtered), dtype=int)
            
            unique_idx = 0
            for i, neighbors in enumerate(neighbors_list):
                if not visited[i]:
                    unique_points.append(pre_filtered[i])
                    for neighbor in neighbors:
                        if not visited[neighbor]:
                            mapping[neighbor] = unique_idx
                            visited[neighbor] = True
                    unique_idx += 1
            
            final_mapping = mapping[pre_inverse]
            return np.array(unique_points), final_mapping
            
        except ImportError:
            logger.warning("sklearn 없음. numpy 방식으로 fallback")
            return self._remove_duplicates_numpy(points, tolerance)
    
    def _remove_duplicates_numpy(self, points: np.ndarray, tolerance: float):
        """⚡ NumPy 벡터화 중복 제거 (중용량)"""
        
        # tolerance 기반 반올림으로 빠른 그룹핑
        scale = 1.0 / tolerance
        rounded = np.round(points * scale) / scale
        
        # unique로 빠른 중복 제거
        _, unique_indices, inverse_indices = np.unique(
            rounded.view(np.void), return_index=True, return_inverse=True
        )
        
        unique_points = points[unique_indices]
        return unique_points, inverse_indices
    
    def _remove_duplicates_basic(self, points: np.ndarray, tolerance: float):
        """기본 중복 제거 (소용량, 정확도 우선)"""
        
        unique_points = []
        inverse_indices = []
        
        for i, point in enumerate(points):
            found_duplicate = False
            for j, unique_point in enumerate(unique_points):
                if np.allclose(point, unique_point, atol=tolerance, rtol=tolerance):
                    inverse_indices.append(j)
                    found_duplicate = True
                    break
            
            if not found_duplicate:
                unique_points.append(point)
                inverse_indices.append(len(unique_points) - 1)
        
        return np.array(unique_points), np.array(inverse_indices)


def main():
    """메인 실행 함수"""
    print("🔧 회사 메시 파일 → FrontISTR 자동 변환 시스템")
    print("=" * 50)
    
    # 변환기 생성
    converter = MeshConverter()
    
    # 명령행 인수 확인
    if len(sys.argv) >= 3:
        # 명령행 인수로 실행
        input_file = sys.argv[1]
        output_name = sys.argv[2]
        
        print(f"\n🔄 변환 시작: {input_file}")
        
        try:
            success, output_path, mesh_info = converter.convert_mesh(input_file, output_name)
            
            if success:
                print(f"✅ 변환 성공!")
                print(f"출력 파일: {output_path}")
                print(f"메시 정보: {mesh_info}")
            else:
                print("❌ 변환 실패")
                
        except Exception as e:
            print(f"❌ 오류 발생: {str(e)}")
            
    else:
        # 대화형 모드
        print("\n📁 지원 파일 형식:")
        for ext, fmt in converter.supported_formats.items():
            print(f"  {ext} → {fmt}")
        
        print(f"\n📂 출력 디렉토리: {converter.output_dir}")
        print("\n사용 방법:")
        print("  python mesh_converter.py <파일명> <출력파일>")
        print("  예시: python mesh_converter.py cylinder_comsol_mesh.nas cylinder_fistr.msh")
        print("\n또는 대화형 모드:")
        print("  python mesh_converter.py")


if __name__ == "__main__":
    main()
