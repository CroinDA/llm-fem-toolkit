#!/usr/bin/env python3
"""
⚡ 빠른 확인 도구
실행 결과를 빠르게 확인할 수 있는 간단한 도구
"""

import os
import sys
from pathlib import Path
import subprocess
from datetime import datetime
import json

class QuickChecker:
    """빠른 확인을 위한 도구"""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent  # ai_converters 루트
        self.data_dir = self.base_dir.parent / "data"
        self.results_dir = self.base_dir.parent / "results"
    
    def check_system_status(self):
        """시스템 상태 확인"""
        print("🔍 시스템 상태 확인")
        print("=" * 50)
        
        # 1. Python 환경
        print(f"🐍 Python: {sys.version.split()[0]}")
        
        # 2. 필수 라이브러리
        required_libs = ['meshio', 'numpy', 'transformers', 'torch']
        for lib in required_libs:
            try:
                __import__(lib)
                print(f"✅ {lib}: 설치됨")
            except ImportError:
                print(f"❌ {lib}: 설치 필요")
        
        # 3. 디렉토리 존재 확인
        dirs_to_check = [
            ("data", self.data_dir),
            ("results", self.results_dir),
            ("ai_converters", self.base_dir)
        ]
        
        print(f"\n📁 디렉토리 상태:")
        for name, path in dirs_to_check:
            if path.exists():
                file_count = len(list(path.glob("*"))) if path.is_dir() else 0
                print(f"✅ {name}: 존재 ({file_count}개 파일)")
            else:
                print(f"❌ {name}: 존재하지 않음")
        
        # 4. 실행 가능한 파일들
        executables = [
            ("main.py", self.base_dir / "main.py"),
            ("test_runner.py", self.base_dir / "tools" / "test_runner.py"),
            ("enhanced_llm_base.py", self.base_dir / "nlp_engines" / "enhanced_llm_base.py")
        ]
        print(f"\n🚀 실행 파일:")
        for name, path in executables:
            if path.exists():
                print(f"✅ {name}: 존재")
            else:
                print(f"❌ {name}: 존재하지 않음")
    
    def check_latest_results(self):
        """최근 실행 결과 확인"""
        print("\n📊 최근 실행 결과")
        print("=" * 50)
        
        # 변환된 파일들
        if self.results_dir.exists():
            # 모든 하위 폴더에서 .msh 파일 찾기
            converted_files = sorted(self.results_dir.glob("**/*.msh"), 
                                   key=lambda x: x.stat().st_mtime, reverse=True)
            if converted_files:
                print("🔄 최근 변환된 파일들:")
                for i, f in enumerate(converted_files[:3]):
                    size = f.stat().st_size
                    mtime = datetime.fromtimestamp(f.stat().st_mtime)
                    print(f"  {i+1}. {f.name} ({size:,} bytes, {mtime.strftime('%m-%d %H:%M')})")
            else:
                print("🔄 변환된 파일 없음")
        
        # 해석 결과 파일들
        analysis_files = sorted(self.data_dir.glob("*_llm_analysis.*"), 
                               key=lambda x: x.stat().st_mtime, reverse=True)
        if analysis_files:
            print("\n⚙️ 최근 해석 결과:")
            for i, f in enumerate(analysis_files[:5]):
                size = f.stat().st_size
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                print(f"  {i+1}. {f.name} ({size:,} bytes, {mtime.strftime('%m-%d %H:%M')})")
        else:
            print("\n⚙️ 해석 결과 없음")
        
        # 시각화 파일들
        vis_files = sorted(self.data_dir.glob("*.pvtu"), 
                          key=lambda x: x.stat().st_mtime, reverse=True)
        if vis_files:
            print("\n🎨 최근 시각화 파일:")
            for i, f in enumerate(vis_files[:3]):
                size = f.stat().st_size
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                print(f"  {i+1}. {f.name} ({size:,} bytes, {mtime.strftime('%m-%d %H:%M')})")
        else:
            print("\n🎨 시각화 파일 없음")
    
    def quick_test(self, command: str = None):
        """빠른 테스트 실행"""
        if not command:
            # 기본 테스트 명령들
            test_commands = [
                "파일 목록을 보여줘",
                "도움말"
            ]
            
            # 사용 가능한 파일이 있으면 변환 테스트 추가
            nas_files = list(self.data_dir.glob("*.nas"))
            if nas_files:
                test_commands.append(f"{nas_files[0].name}를 변환해줘")
        else:
            test_commands = [command]
        
        print(f"\n🧪 빠른 테스트 실행")
        print("=" * 50)
        
        for i, cmd in enumerate(test_commands, 1):
            print(f"\n{i}. 테스트: '{cmd}'")
            print("-" * 30)
            
            try:
                result = subprocess.run(
                    [sys.executable, "main.py", cmd],
                    cwd=self.base_dir,  # ai_converters 루트
                    capture_output=True,
                    text=True,
                    timeout=60  # 1분 타임아웃
                )
                
                if result.returncode == 0:
                    print("✅ 성공")
                    # 출력의 마지막 몇 줄만 보여줌
                    output_lines = result.stdout.strip().split('\n')
                    if len(output_lines) > 5:
                        print("📤 출력 (마지막 5줄):")
                        for line in output_lines[-5:]:
                            print(f"   {line}")
                    else:
                        print("📤 출력:")
                        print(result.stdout)
                else:
                    print(f"❌ 실패 (코드: {result.returncode})")
                    if result.stderr:
                        print(f"오류: {result.stderr}")
                        
            except subprocess.TimeoutExpired:
                print("⏰ 타임아웃 (1분)")
            except Exception as e:
                print(f"❌ 실행 오류: {e}")
    
    def open_results_folder(self):
        """결과 폴더들 열기"""
        print("\n📁 결과 폴더 열기")
        print("=" * 50)
        
        folders_to_open = [
            ("데이터 폴더", self.data_dir),
            ("변환 결과", self.results_dir)
        ]
        
        for name, folder in folders_to_open:
            if folder.exists():
                try:
                    if sys.platform == "darwin":  # macOS
                        subprocess.run(["open", str(folder)])
                    elif sys.platform == "win32":  # Windows
                        os.startfile(str(folder))
                    else:  # Linux
                        subprocess.run(["xdg-open", str(folder)])
                    print(f"✅ {name} 열림: {folder}")
                except Exception as e:
                    print(f"❌ {name} 열기 실패: {e}")
            else:
                print(f"❌ {name} 존재하지 않음: {folder}")
    
    def show_file_info(self, filename: str = None):
        """파일 정보 상세 보기"""
        if not filename:
            print("사용 가능한 파일들:")
            all_files = []
            
            # 원본 파일들
            for ext in ['.nas', '.stl']:
                files = list(self.data_dir.glob(f"*{ext}"))
                all_files.extend([(f, '원본') for f in files])
            
            # 변환된 파일들
            if self.results_dir.exists():
                files = list(self.results_dir.glob("**/*.msh"))
                all_files.extend([(f, '변환됨') for f in files])
            
            # 결과 파일들
            files = list(self.data_dir.glob("*.pvtu"))
            all_files.extend([(f, '시각화') for f in files])
            
            for i, (file_path, file_type) in enumerate(all_files[:10], 1):
                size = file_path.stat().st_size
                print(f"  {i}. {file_path.name} ({file_type}, {size:,} bytes)")
            
            return
        
        # 특정 파일 정보
        file_paths = [
            self.data_dir / filename,
            self.converted_dir / filename,
        ]
        
        for file_path in file_paths:
            if file_path.exists():
                self._show_detailed_file_info(file_path)
                return
        
        print(f"❌ 파일을 찾을 수 없습니다: {filename}")
    
    def _show_detailed_file_info(self, file_path: Path):
        """파일 상세 정보 표시"""
        stat = file_path.stat()
        
        print(f"\n📄 파일 정보: {file_path.name}")
        print("=" * 50)
        print(f"📁 경로: {file_path}")
        print(f"📏 크기: {stat.st_size:,} bytes ({stat.st_size/1024/1024:.2f} MB)")
        print(f"📅 수정: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 파일 타입별 추가 정보
        if file_path.suffix.lower() == '.msh':
            try:
                import meshio
                mesh = meshio.read(file_path)
                print(f"🔢 노드 수: {len(mesh.points):,}")
                print(f"🔺 요소 수: {sum(len(cell_block.data) for cell_block in mesh.cells):,}")
                print(f"📊 요소 타입: {[cell_block.type for cell_block in mesh.cells]}")
            except Exception as e:
                print(f"⚠️ 메시 정보 읽기 실패: {e}")


def main():
    """메인 실행 함수"""
    checker = QuickChecker()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == "status":
            checker.check_system_status()
        elif command == "results":
            checker.check_latest_results()
        elif command == "test":
            test_cmd = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else None
            checker.quick_test(test_cmd)
        elif command == "open":
            checker.open_results_folder()
        elif command == "info":
            filename = sys.argv[2] if len(sys.argv) > 2 else None
            checker.show_file_info(filename)
        else:
            print(f"알 수 없는 명령: {command}")
            print("사용법: python quick_check.py [status|results|test|open|info] [추가인수]")
    else:
        # 대화형 모드
        print("⚡ 빠른 확인 도구")
        print("=" * 50)
        
        while True:
            print("\n📝 메뉴:")
            print("1. 시스템 상태 확인")
            print("2. 최근 결과 확인")
            print("3. 빠른 테스트")
            print("4. 결과 폴더 열기")
            print("5. 파일 정보 보기")
            print("0. 종료")
            
            choice = input("\n선택: ").strip()
            
            if choice == '0':
                print("👋 종료합니다.")
                break
            elif choice == '1':
                checker.check_system_status()
            elif choice == '2':
                checker.check_latest_results()
            elif choice == '3':
                test_cmd = input("테스트할 명령 (엔터=기본 테스트): ").strip()
                checker.quick_test(test_cmd if test_cmd else None)
            elif choice == '4':
                checker.open_results_folder()
            elif choice == '5':
                filename = input("파일명 (엔터=목록 보기): ").strip()
                checker.show_file_info(filename if filename else None)
            else:
                print("❌ 잘못된 선택입니다.")


if __name__ == "__main__":
    main()
