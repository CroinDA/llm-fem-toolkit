#!/usr/bin/env python3
"""
🎨 시각화 모듈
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
    
    def __init__(self):
        super().__init__()
        logger.info("시각화 핸들러 초기화 완료")
    
    def launch_paraview_simple(self, pvtu_path: str) -> bool:
        """간단하고 확실한 ParaView 실행"""
        try:
            # 가장 간단한 방법: 파일 더블클릭과 동일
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
        # 특정 파일이 지정된 경우
        source_file = analysis.get('source_file')
        if source_file and source_file.endswith('.pvtu'):
            return self.visualize_file(source_file)
        
        # .pvtu 파일 자동 검색
        pvtu_files = self.find_pvtu_files()
        
        if not pvtu_files:
            return """❌ 시각화할 .pvtu 파일이 없습니다.
            
먼저 FrontISTR 해석을 실행하세요:
  • "cylinder.msh를 해석해줘"
  • "파일명.msh를 시뮬레이션해줘"
"""
        
        # 파일이 1개면 바로 실행, 여러 개면 선택 옵션 제공
        if len(pvtu_files) == 1:
            return self.visualize_file(pvtu_files[0].name)
        else:
            return self.show_visualization_options(pvtu_files)
    
    def find_pvtu_files(self) -> List[Path]:
        """data 폴더에서 .pvtu 파일 찾기"""
        pvtu_files = list(self.data_dir.glob("*.pvtu"))
        return pvtu_files
    
    def show_visualization_options(self, pvtu_files: List[Path]) -> str:
        """시각화 가능한 파일 목록과 자동 선택 제공"""
        # 파일을 최신순으로 정렬
        sorted_files = sorted(pvtu_files, key=lambda f: f.stat().st_mtime, reverse=True)
        
        # 가장 최신 파일 자동 실행
        latest_file = sorted_files[0]
        
        # 선택 옵션 표시
        result = f"""🎨 시각화 가능한 파일이 {len(pvtu_files)}개 있습니다.

📋 **자동 선택**: 가장 최근 파일을 실행합니다.
🚀 **실행 중**: {latest_file.name}

📁 **전체 파일 목록** (최신순):
"""
        
        for i, file_path in enumerate(sorted_files[:5], 1):  # 최대 5개 표시
            file_time = file_path.stat().st_mtime
            import datetime
            time_str = datetime.datetime.fromtimestamp(file_time).strftime("%m-%d %H:%M")
            result += f"  {i}. {file_path.name} ({time_str})\n"
        
        if len(sorted_files) > 5:
            result += f"  ... 및 {len(sorted_files) - 5}개 더\n"
        
        result += f"""
💡 **특정 파일 선택 방법**:
  • "파일명.pvtu를 시각화해줘"
  • "cylinder_vis.pvtu를 보여줘"

"""
        
        # 가장 최신 파일 자동 실행
        visualization_result = self.visualize_file(latest_file.name)
        return result + visualization_result
    
    def visualize_file(self, pvtu_file: str) -> str:
        """특정 .pvtu 파일을 ParaView로 시각화"""
        pvtu_path = self.data_dir / pvtu_file
        
        if not pvtu_path.exists():
            return f"❌ 파일을 찾을 수 없습니다: {pvtu_file}"
        
        try:
            # ParaView 실행 (절대 경로 사용)
            pvtu_abs_path = os.path.abspath(pvtu_path)
            
            # 간단하고 확실한 실행 방법
            success = self.launch_paraview_simple(pvtu_abs_path)
            launch_method = "macOS open (파일 연결)"
            
            # 백업 방법들
            if not success:
                try:
                    subprocess.Popen(
                        ["open", "-a", "ParaView", pvtu_abs_path],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                    launch_method = "macOS open -a ParaView"
                    success = True
                except:
                    pass
            
            if success:
                return f"""🎨 ParaView 시각화 시작!
📁 파일: {pvtu_file}
📂 전체 경로: {pvtu_abs_path}
🚀 실행 방법: {launch_method}
            
💡 ParaView에서 확인할 수 있는 데이터:
  • DISPLACEMENT (변형)
  • NodalMISES (응력)
  • NodalSTRESS (상세 응력)

🚨 **ParaView 단계별 사용법** (중요!):

1️⃣ **Properties 패널 확인**:
   • 화면 왼쪽에 Properties 패널이 있는지 확인
   • 없다면: View → Properties 메뉴로 활성화

2️⃣ **Apply 버튼 클릭**:
   • Properties 패널 하단의 큰 "Apply" 버튼 클릭
   • 이 단계가 없으면 아무것도 표시되지 않음!

3️⃣ **데이터 확인**:
   • Pipeline Browser에서 데이터 로드 상태 확인
   • Information 패널에서 Points/Cells 개수 확인

4️⃣ **시각화 설정**:
   • Coloring을 NodalMISES로 변경
   • Extract Surface 필터 적용 (Filters → Alphabetical → Extract Surface)
   • 다시 Apply 클릭

🔧 **문제 해결**:
   • 빈 화면이면: Apply 버튼을 반드시 클릭
   • Apply 버튼이 안 보이면: Properties 패널 활성화
   • 데이터가 0이면: 파일 경로 문제 - 수동으로 File → Open
"""
            else:
                return f"""⚠️ ParaView 자동 실행 실패
            
📂 파일 경로: {pvtu_abs_path}

🔧 수동으로 실행해주세요:
1. 터미널에서:
   paraview "{pvtu_abs_path}"

2. 또는 ParaView를 먼저 실행 후:
   File → Open → {pvtu_file} 선택

3. 또는 Finder에서:
   {pvtu_file}을 더블클릭
"""
                
        except Exception as e:
            return f"""❌ ParaView 실행 중 오류: {str(e)}
            
📂 파일 경로: {pvtu_abs_path}

🔧 수동으로 실행해주세요:
1. 터미널에서:
   cd "{self.data_dir}"
   paraview {pvtu_file}

2. 또는:
   open -a ParaView {pvtu_file}
"""
    
    def list_visualization_files(self) -> str:
        """시각화 가능한 파일 목록 반환"""
        pvtu_files = self.find_pvtu_files()
        
        if not pvtu_files:
            return "❌ 시각화 가능한 .pvtu 파일이 없습니다."
        
        result = "🎨 시각화 가능한 파일 목록:\n\n"
        
        # 파일을 최신순으로 정렬
        sorted_files = sorted(pvtu_files, key=lambda f: f.stat().st_mtime, reverse=True)
        
        for i, file_path in enumerate(sorted_files, 1):
            size = file_path.stat().st_size / 1024  # KB
            mtime = file_path.stat().st_mtime
            import datetime
            time_str = datetime.datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
            
            result += f"  {i}. {file_path.name}\n"
            result += f"     크기: {size:.1f} KB, 생성: {time_str}\n\n"
        
        result += "💡 시각화하려면: '시각화해줘' 또는 '파일명.pvtu를 보여줘'"
        
        return result
    
    def get_paraview_tips(self) -> str:
        """ParaView 사용 팁 반환"""
        return """🎨 ParaView 사용 가이드

📊 기본 시각화:
  1. 파일 로드 후 Apply 클릭
  2. Coloring을 NodalMISES로 변경 (응력 보기)
  3. Play 버튼으로 시간 스텝 확인

🔧 필터 사용법:
  • Extract Surface: 부피 메시의 표면만 추출
  • Slice: 특정 평면으로 자르기
  • Clip: 일부분 제거하여 내부 보기
  • Warp By Vector: 변형 확대해서 보기

🎨 시각화 옵션:
  • Opacity: 투명도 조절 (0.3-0.7 추천)
  • Color Map: 색상 범위 조절
  • Animation: 시간에 따른 변화 확인
  • Screenshot: 결과 이미지 저장

💡 팁:
  • 0000: 초기 상태 (하중 적용 전)
  • 0001: 최종 상태 (하중 적용 후)
  • NodalMISES: 등가응력 (von Mises stress)
  • DISPLACEMENT: 변형량
"""
