#!/usr/bin/env python3
"""
🧪 LLM 변환기 테스트 및 확인 도구
실행 결과를 쉽게 확인할 수 있는 간단한 도구
"""

import os
import sys
from pathlib import Path
import subprocess
import json
from datetime import datetime

class TestRunner:
    """테스트 실행 및 결과 확인"""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent  # ai_converters 루트
        self.data_dir = self.base_dir.parent / "data"
        self.results_dir = self.base_dir / "tools" / "test_results"
        self.results_dir.mkdir(exist_ok=True)
        
    def list_available_files(self):
        """사용 가능한 파일 목록 출력"""
        print("\n📁 사용 가능한 파일들:")
        print("=" * 50)
        
        nas_files = list(self.data_dir.glob("*.nas"))
        stl_files = list(self.data_dir.glob("*.stl"))
        msh_files = list(self.data_dir.glob("*.msh"))
        
        if nas_files:
            print("🔷 NAS 파일:")
            for f in nas_files:
                print(f"  • {f.name}")
        
        if stl_files:
            print("\n🔶 STL 파일:")
            for f in stl_files:
                print(f"  • {f.name}")
                
        if msh_files:
            print("\n🔸 MSH 파일:")
            for f in msh_files:
                print(f"  • {f.name}")
    
    def test_command(self, command):
        """명령 테스트 실행"""
        print(f"\n🧪 테스트 명령: '{command}'")
        print("=" * 60)
        
        try:
            # llm.py 실행
            result = subprocess.run(
                [sys.executable, "main.py", command],
                cwd=self.base_dir,  # ai_converters 루트
                capture_output=True,
                text=True,
                timeout=300  # 5분 타임아웃
            )
            
            # 결과 저장
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            result_file = self.results_dir / f"test_{timestamp}.json"
            
            test_result = {
                "timestamp": timestamp,
                "command": command,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "success": result.returncode == 0
            }
            
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(test_result, f, ensure_ascii=False, indent=2)
            
            # 결과 출력
            print(f"📊 실행 결과 (코드: {result.returncode})")
            print("-" * 40)
            
            if result.stdout:
                print("📤 출력:")
                print(result.stdout)
            
            if result.stderr:
                print("⚠️ 오류:")
                print(result.stderr)
            
            print(f"\n💾 결과가 저장됨: {result_file}")
            
            return test_result
            
        except subprocess.TimeoutExpired:
            print("⏰ 타임아웃 (5분)")
            return {"success": False, "error": "timeout"}
        except Exception as e:
            print(f"❌ 실행 오류: {e}")
            return {"success": False, "error": str(e)}
    
    def check_results(self):
        """최근 실행 결과들 확인"""
        print("\n📋 최근 테스트 결과:")
        print("=" * 50)
        
        result_files = sorted(self.results_dir.glob("test_*.json"), reverse=True)
        
        if not result_files:
            print("🔍 아직 테스트 결과가 없습니다.")
            return
        
        for i, result_file in enumerate(result_files[:5]):  # 최근 5개만
            try:
                with open(result_file, 'r', encoding='utf-8') as f:
                    result = json.load(f)
                
                status = "✅ 성공" if result.get("success") else "❌ 실패"
                print(f"{i+1}. {result['timestamp']} - {status}")
                print(f"   명령: {result['command']}")
                print(f"   파일: {result_file.name}")
                print()
                
            except Exception as e:
                print(f"❌ {result_file.name} 읽기 실패: {e}")
    
    def check_output_files(self):
        """생성된 출력 파일들 확인"""
        print("\n📁 생성된 파일들 확인:")
        print("=" * 50)
        
        # 변환된 메시 파일
        converted_dir = self.base_dir / "converted_meshes"
        if converted_dir.exists():
            converted_files = list(converted_dir.glob("*"))
            if converted_files:
                print("🔄 변환된 메시 파일:")
                for f in converted_files:
                    size = f.stat().st_size if f.is_file() else 0
                    print(f"  • {f.name} ({size:,} bytes)")
        
        # 해석 결과 파일
        analysis_files = list(self.data_dir.glob("*_llm_analysis.*"))
        if analysis_files:
            print("\n⚙️ 해석 결과 파일:")
            for f in analysis_files:
                size = f.stat().st_size
                print(f"  • {f.name} ({size:,} bytes)")
        
        # 시각화 파일
        vis_files = list(self.data_dir.glob("*.pvtu"))
        if vis_files:
            print("\n🎨 시각화 파일:")
            for f in vis_files:
                size = f.stat().st_size
                print(f"  • {f.name} ({size:,} bytes)")

def main():
    """메인 실행 함수"""
    runner = TestRunner()
    
    print("🧪 LLM 변환기 테스트 도구")
    print("=" * 50)
    
    while True:
        print("\n📝 메뉴:")
        print("1. 사용 가능한 파일 목록")
        print("2. 명령 테스트 실행")
        print("3. 최근 테스트 결과 확인")
        print("4. 생성된 파일들 확인")
        print("5. 자동 테스트 (전체 프로세스)")
        print("0. 종료")
        
        choice = input("\n선택: ").strip()
        
        if choice == '0':
            print("👋 종료합니다.")
            break
        elif choice == '1':
            runner.list_available_files()
        elif choice == '2':
            command = input("테스트할 명령을 입력하세요: ").strip()
            if command:
                runner.test_command(command)
        elif choice == '3':
            runner.check_results()
        elif choice == '4':
            runner.check_output_files()
        elif choice == '5':
            print("\n🚀 자동 테스트 시작...")
            test_commands = [
                "cylinder_comsol_mesh.nas를 전체 과정 실행해줘",
                "파일 목록을 보여줘",
                "도움말"
            ]
            for cmd in test_commands:
                runner.test_command(cmd)
                print("\n" + "="*60)
        else:
            print("❌ 잘못된 선택입니다.")

if __name__ == "__main__":
    main()
