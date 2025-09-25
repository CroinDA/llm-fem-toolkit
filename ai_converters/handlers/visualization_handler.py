#!/usr/bin/env python3
"""
🎨 시각화 모듈 (수정됨)
ParaView 시각화 기능 담당
"""

import os
import subprocess
from pathlib import Path
from typing import Dict, List
import logging

from nlp_engines.enhanced_llm_base import EnhancedLLMBase

logger = logging.getLogger(__name__)


class VisualizationHandler(EnhancedLLMBase):
    """
    ParaView 시각화 기능 처리 클래스
    .pvtu 파일을 ParaView로 시각화
    """
    
    def __init__(self, shared_session_dir=None):
        super().__init__()
        self.shared_session_dir = shared_session_dir
        logger.info("시각화 핸들러 초기화 완료")
    
    def find_pvtu_files(self) -> List[Path]:
        """세션 폴더에서 .pvtu 파일 찾기"""
        pvtu_files = []
        
        # 공유 세션 디렉토리에서 검색
        if self.shared_session_dir:
            session_dir = Path(self.shared_session_dir)
            if session_dir.exists():
                pvtu_files.extend(list(session_dir.glob("*.pvtu")))
        
        # results 폴더의 모든 세션에서 검색
        results_dir = Path("../results")
        if results_dir.exists():
            for session_dir in results_dir.glob("session_*"):
                pvtu_files.extend(list(session_dir.glob("*.pvtu")))
        
        return pvtu_files
    
    def launch_paraview_simple(self, pvtu_path: str) -> bool:
        """간단하고 확실한 ParaView 실행"""
        try:
            # macOS에서 파일 열기
            result = subprocess.run(
                ["open", pvtu_path],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def handle_visualize_command(self, analysis: Dict) -> str:
        """시각화 명령 처리"""
        print("🎨 ParaView 시각화 실행 중...")
        
        # .pvtu 파일 자동 검색
        pvtu_files = self.find_pvtu_files()
        
        if not pvtu_files:
            return """❌ 시각화할 .pvtu 파일이 없습니다.
            
먼저 FrontISTR 해석을 실행하세요:
  • "cylinder.msh를 해석해줘"
  • "파일명.msh를 시뮬레이션해줘"
"""
        
        # 가장 최신 파일 선택
        latest_file = max(pvtu_files, key=lambda f: f.stat().st_mtime)
        
        print(f"📁 시각화 파일 발견: {latest_file.name}")
        
        # ParaView 실행
        success = self.launch_paraview_simple(str(latest_file))
        
        if success:
            return f"""✅ ParaView 시각화 실행 완료!
📁 파일: {latest_file.name}
🎨 ParaView가 실행되었습니다.

💡 **팁**: ParaView에서 결과를 확인하세요:
  • 변위, 응력, 변형률 등을 시각화할 수 있습니다
  • 컬러맵과 등고선을 조정하여 결과를 분석하세요
"""
        else:
            return f"""❌ ParaView 실행 실패
📁 파일: {latest_file.name}

💡 **수동 실행**: 파일을 더블클릭하여 ParaView로 열어보세요.
"""