#!/usr/bin/env python3
"""
🤖 LLM 메시 변환기 메인 실행 파일
모듈화된 시스템의 통합 인터페이스
"""

import sys
from typing import Dict
import logging

from nlp_engines.enhanced_llm_base import EnhancedLLMBase
from handlers.converter_handler import ConverterHandler
from handlers.analysis_handler import AnalysisHandler
from handlers.visualization_handler import VisualizationHandler

logger = logging.getLogger(__name__)


class LLMProcessor:
    """
    LLM 메시 변환기 메인 클래스
    모든 모듈을 통합하여 자연어 명령 처리
    """
    
    def __init__(self):
        # 기존 모듈 초기화 (기존대로 EnhancedLLMBase 사용)
        from datetime import datetime
        from pathlib import Path
        
        print("🤖 LLM 기반 자연어 메시 변환기 (v2.0)")
        print("=" * 60)
        print("🔧 모델 로드 중...")
        
        self.base = EnhancedLLMBase()
        
        # 세션 디렉토리 생성
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = Path("../results") / f"session_{timestamp}"
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # 핸들러 초기화 (공유 세션 디렉토리 사용)
        self.converter = ConverterHandler(shared_session_dir=self.session_dir)
        self.analyzer = AnalysisHandler(shared_session_dir=self.session_dir)
        self.visualizer = VisualizationHandler(shared_session_dir=self.session_dir)
        
        print("✅ 초기화 완료!")
    
    def process_command(self, user_input: str) -> str:
        """
        자연어 명령 처리 및 실행
        
        Args:
            user_input: 사용자 자연어 입력
            
        Returns:
            처리 결과 메시지
        """
        logger.info(f"사용자 입력: {user_input}")
        
        # 자연어 분석
        analysis = self.base.process_natural_language(user_input)
        
        # 명령별 라우팅
        command = analysis['command']
        
        try:
            if command == 'convert':
                return self.converter.handle_convert_command(analysis)
            elif command == 'analyze':
                # 파일 분석인지 메시 분석인지 구분
                source_file = analysis.get('source_file')
                if source_file and source_file.endswith('.msh'):
                    return self.analyzer.handle_mesh_analysis_command(analysis)
                else:
                    return self.converter.handle_analyze_command(analysis)
            elif command == 'simulate':
                return self.analyzer.handle_simulate_command(analysis)
            elif command == 'visualize':
                return self.visualizer.handle_visualize_command(analysis)
            elif command == 'full_process':
                return self._handle_full_process_command(analysis)
            elif command == 'list':
                return self.converter.handle_list_command(analysis)
            elif command == 'help':
                return self.base.get_help_message()
            else:
                return self._handle_unknown_command(user_input)
                
        except Exception as e:
            logger.error(f"명령 처리 중 오류: {e}")
            return f"❌ 처리 중 오류가 발생했습니다: {str(e)}"
    
    def _handle_full_process_command(self, analysis: Dict) -> str:
        """전체 프로세스 명령 처리 (변환 → 해석 → 시각화)"""
        source_file = analysis.get('source_file')
        
        if not source_file:
            nas_files = self.base.list_files('nas')
            stl_files = self.base.list_files('stl')
            
            if nas_files or stl_files:
                suggestion = "전체 프로세스를 실행할 파일을 선택하세요:\n"
                for f in (nas_files + stl_files)[:5]:
                    suggestion += f"  • {f}\n"
                return f"파일명을 지정해주세요.\n\n{suggestion}"
            else:
                return "❌ data 폴더에 변환 가능한 파일(.nas, .stl)이 없습니다."
        
        result_messages = []
        
        # Step 1: 변환
        result_messages.append("🔄 Step 1: 메시 변환")
        if source_file.endswith(('.nas', '.stl')):
            convert_result = self.converter.handle_convert_command(analysis)
            result_messages.append(convert_result)
            
            # 변환된 파일명 추출 (성공 여부와 관계없이)
            from pathlib import Path
            converted_file = f"{Path(source_file).stem}_converted.msh"
            
            # Step 2: 해석 (변환 결과와 관계없이 시도)
            result_messages.append("\n⚙️ Step 2: FrontISTR 해석")
            sim_analysis = {'source_file': converted_file}
            sim_result = self.analyzer.handle_simulate_command(sim_analysis)
            result_messages.append(sim_result)
            
            # Step 3: 시각화 (해석 결과와 관계없이 시도)
            result_messages.append("\n🎨 Step 3: 시각화")
            vis_result = self.visualizer.handle_visualize_command({})
            result_messages.append(vis_result)
            
            # 완료 메시지
            result_messages.append(f"\n🎉 전체 프로세스 실행 완료!")
            result_messages.append(f"📁 원본: {source_file}")
            result_messages.append(f"📁 변환: {converted_file}")
            result_messages.append(f"⚙️ 해석: 시도됨")
            result_messages.append(f"🎨 시각화: 시도됨")
        else:
            result_messages.append(f"❌ 지원하지 않는 파일 형식: {source_file}")
        
        return "\n".join(result_messages)
    
    def _handle_unknown_command(self, user_input: str) -> str:
        """알 수 없는 명령 처리"""
        return f"""❓ 명령을 이해하지 못했습니다: "{user_input}"

🗣️ 다음과 같이 말해보세요:

🔄 변환:
  • "cylinder.nas를 변환해줘"
  • "파일을 바꿔줘"

⚙️ 해석:
  • "cylinder.msh를 해석해줘"
  • "시뮬레이션 해줘"

🎨 시각화:
  • "시각화해줘"
  • "결과를 보여줘"

🚀 전체:
  • "cylinder.nas를 전체 과정 실행해줘"
  • "처음부터 끝까지 해줘"

📁 관리:
  • "파일 목록"
  • "도움말"
"""


def main():
    """메인 실행 함수"""
    print("🤖 LLM 기반 자연어 메시 변환기 (모듈화 버전)")
    print("=" * 60)
    
    processor = LLMProcessor()
    
    if len(sys.argv) > 1:
        # 명령행 인수로 실행
        user_input = " ".join(sys.argv[1:])
        result = processor.process_command(user_input)
        print(result)
    else:
        # 대화형 모드
        print("\n💬 자연어로 명령해보세요 (종료: 'quit')")
        print("📝 예시:")
        print("  • 'cylinder.nas를 변환해줘'")
        print("  • 'cylinder.msh를 해석해줘'") 
        print("  • '시각화해줘'")
        print("  • 'cylinder.nas를 전체 과정 실행해줘'")
        print("  • '도움말'\n")
        
        while True:
            try:
                user_input = input("🗣️  ").strip()
                
                if user_input.lower() in ['quit', '종료', 'exit']:
                    print("👋 안녕히 계세요!")
                    break
                
                if not user_input:
                    continue
                
                result = processor.process_command(user_input)
                print(f"\n🤖 {result}\n")
                
            except KeyboardInterrupt:
                print("\n👋 안녕히 계세요!")
                break
            except Exception as e:
                print(f"\n❌ 오류: {e}\n")


if __name__ == "__main__":
    main()
