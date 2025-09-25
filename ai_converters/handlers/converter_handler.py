#!/usr/bin/env python3
"""
🔄 변환 모듈
메시 파일 변환 기능 담당
"""

import sys
from pathlib import Path
from typing import Dict, List, Tuple
import logging

from nlp_engines.enhanced_llm_base import EnhancedLLMBase

# utilities/mesh_converter 동적 임포트
utilities_dir = Path(__file__).parent.parent / "utilities"
sys.path.append(str(utilities_dir))

import importlib.util
spec = importlib.util.spec_from_file_location("mesh_converter", utilities_dir / "mesh_converter.py")
mesh_converter_module = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(mesh_converter_module)
    MeshConverter = mesh_converter_module.MeshConverter
except Exception as e:
    logging.error(f"mesh_converter 임포트 실패: {e}")
    sys.exit(1)

logger = logging.getLogger(__name__)


class ConverterHandler(EnhancedLLMBase):
    """
    변환 기능 처리 클래스
    .nas/.stl → .msh 변환 담당
    """
    
    def __init__(self, shared_session_dir=None):
        super().__init__()
        self.mesh_converter = MeshConverter(shared_session_dir=shared_session_dir)
        logger.info("변환 핸들러 초기화 완료")
    
    def handle_convert_command(self, analysis: Dict) -> str:
        """변환 명령 처리"""
        source_file = analysis.get('source_file')
        target_file = analysis.get('target_file')
        
        if not source_file:
            # 파일명이 명시되지 않은 경우, 사용 가능한 파일 제안
            nas_files = self.list_files('nas')
            stl_files = self.list_files('stl')
            
            if nas_files or stl_files:
                suggestion = "사용 가능한 파일:\n"
                for f in nas_files[:3]:  # 최대 3개만 표시
                    suggestion += f"  • {f}\n"
                for f in stl_files[:3]:
                    suggestion += f"  • {f}\n"
                return f"변환할 파일명을 지정해주세요.\n\n{suggestion}"
            else:
                return "data 폴더에 변환 가능한 파일(.nas, .stl)이 없습니다."
        
        # 변환 실행
        success, result_path, mesh_info = self.convert_file(source_file, target_file)
        
        if success:
            return f"""✅ 변환 완료!
📁 결과 파일: {Path(result_path).name}
📊 메시 정보:
  • 점: {mesh_info.get('num_points', 'N/A'):,}개
  • 요소: {mesh_info.get('num_cells', 'N/A'):,}개
  • 타입: {mesh_info.get('cell_types', 'N/A')}
"""
        else:
            return f"❌ 변환 실패: {result_path}"
    
    def convert_file(self, source_file: str, target_file: str = None) -> Tuple[bool, str, Dict]:
        """파일 변환 실행"""
        try:
            # 소스 파일이 data 폴더에 있는지 확인
            source_path = self.data_dir / source_file
            if not source_path.exists():
                return False, f"파일을 찾을 수 없습니다: {source_file}", {}
            
            # 타겟 파일명 생성
            if target_file is None:
                target_file = f"{Path(source_file).stem}_converted.msh"
            
            # 변환 실행
            success, output_path, mesh_info = self.mesh_converter.convert_mesh(source_file, target_file)
            
            if success:
                # 변환된 파일을 data 폴더로 복사
                import shutil
                dest_path = self.data_dir / Path(output_path).name
                shutil.copy(output_path, dest_path)
                
                return True, str(dest_path), mesh_info
            else:
                return False, "변환 실패", {}
                
        except Exception as e:
            logger.error(f"변환 중 오류: {e}")
            return False, str(e), {}
    
    def handle_analyze_command(self, analysis: Dict) -> str:
        """분석 명령 처리 (파일 목록 및 상태)"""
        files = self.list_files()
        if not files:
            return "data 폴더에 분석할 파일이 없습니다."
        
        analysis_result = f"📊 data 폴더 분석 결과:\n\n"
        
        nas_files = self.list_files('nas')
        stl_files = self.list_files('stl')
        msh_files = self.list_files('msh')
        
        analysis_result += f"📁 원본 파일: {len(nas_files + stl_files)}개\n"
        analysis_result += f"🔧 변환 파일: {len(msh_files)}개\n\n"
        
        if nas_files:
            analysis_result += "NAS 파일:\n"
            for f in nas_files[:5]:
                size = (self.data_dir / f).stat().st_size / 1024 / 1024
                analysis_result += f"  • {f} ({size:.1f} MB)\n"
        
        if stl_files:
            analysis_result += "\nSTL 파일:\n"
            for f in stl_files[:5]:
                size = (self.data_dir / f).stat().st_size / 1024 / 1024
                analysis_result += f"  • {f} ({size:.1f} MB)\n"
        
        return analysis_result
    
    def handle_list_command(self, analysis: Dict) -> str:
        """목록 명령 처리"""
        files = self.list_files()
        if not files:
            return "data 폴더가 비어있습니다."
        
        result = "📁 data 폴더 파일 목록:\n\n"
        for f in files:
            size = (self.data_dir / f).stat().st_size / 1024 / 1024
            result += f"  • {f} ({size:.1f} MB)\n"
        
        return result
