#!/usr/bin/env python3
"""
메시 파일 구조 분석 스크립트
FrontISTR에서 올바른 경계조건과 하중을 설정하기 위해 메시 구조를 분석
"""

import sys
from pathlib import Path
import meshio
import numpy as np

def analyze_mesh_structure(mesh_file):
    """메시 파일의 구조를 상세 분석"""
    print(f"🔍 메시 파일 분석: {mesh_file}")
    print("=" * 60)
    
    try:
        # 메시 파일 읽기
        mesh = meshio.read(mesh_file)
        
        # 기본 정보
        print(f"📊 기본 정보:")
        print(f"   - 점(Node) 개수: {len(mesh.points):,}")
        print(f"   - 요소(Element) 개수: {sum(len(cell_block.data) for cell_block in mesh.cells):,}")
        print(f"   - 차원: {mesh.points.shape[1]}D")
        
        # 좌표 범위 분석
        points = mesh.points
        print(f"\n📐 좌표 범위:")
        print(f"   - X: {points[:, 0].min():.3f} ~ {points[:, 0].max():.3f}")
        print(f"   - Y: {points[:, 1].min():.3f} ~ {points[:, 1].max():.3f}")
        print(f"   - Z: {points[:, 2].min():.3f} ~ {points[:, 2].max():.3f}")
        
        # 요소 타입 분석
        print(f"\n🔧 요소 정보:")
        for i, cell_block in enumerate(mesh.cells):
            print(f"   - 블록 {i+1}: {cell_block.type} × {len(cell_block.data)}개")
        
        # 경계면 분석 (Z 좌표 기준)
        z_min = points[:, 2].min()
        z_max = points[:, 2].max()
        z_range = z_max - z_min
        
        # 하단 노드들 (Z가 가장 작은 값)
        bottom_nodes = np.where(np.abs(points[:, 2] - z_min) < z_range * 0.01)[0]
        print(f"\n📍 하단 노드들 (Z={z_min:.3f} 근처):")
        print(f"   - 개수: {len(bottom_nodes)}개")
        print(f"   - 노드 번호: {bottom_nodes[:10].tolist()}{'...' if len(bottom_nodes) > 10 else ''}")
        
        # 상단 노드들 (Z가 가장 큰 값)
        top_nodes = np.where(np.abs(points[:, 2] - z_max) < z_range * 0.01)[0]
        print(f"\n📍 상단 노드들 (Z={z_max:.3f} 근처):")
        print(f"   - 개수: {len(top_nodes)}개")
        print(f"   - 노드 번호: {top_nodes[:10].tolist()}{'...' if len(top_nodes) > 10 else ''}")
        
        # 중심점 근처 노드들
        center_x = (points[:, 0].min() + points[:, 0].max()) / 2
        center_y = (points[:, 1].min() + points[:, 1].max()) / 2
        center_z = (points[:, 2].min() + points[:, 2].max()) / 2
        
        # 중심에서 가까운 노드들 찾기
        distances = np.sqrt((points[:, 0] - center_x)**2 + 
                           (points[:, 1] - center_y)**2 + 
                           (points[:, 2] - center_z)**2)
        center_nodes = np.argsort(distances)[:10]
        
        print(f"\n📍 중심점 근처 노드들:")
        print(f"   - 중심점: ({center_x:.3f}, {center_y:.3f}, {center_z:.3f})")
        print(f"   - 노드 번호: {center_nodes.tolist()}")
        
        # 추천 설정
        print(f"\n💡 FrontISTR 설정 추천:")
        print(f"   - 경계조건(!BOUNDARY): 하단 노드 {bottom_nodes[0]} 고정")
        print(f"   - 하중(!CLOAD): 상단 노드 {top_nodes[0]}에 Z방향 하중")
        print(f"   - 요소 그룹: ALL (모든 요소)")
        
        return {
            'num_points': len(mesh.points),
            'num_elements': sum(len(cell_block.data) for cell_block in mesh.cells),
            'bottom_nodes': bottom_nodes,
            'top_nodes': top_nodes,
            'center_nodes': center_nodes,
            'z_min': z_min,
            'z_max': z_max
        }
        
    except Exception as e:
        print(f"❌ 분석 실패: {str(e)}")
        return None

def main():
    """메인 함수"""
    if len(sys.argv) != 2:
        print("사용법: python analyze_mesh.py <메시파일경로>")
        sys.exit(1)
    
    mesh_file = sys.argv[1]
    if not Path(mesh_file).exists():
        print(f"❌ 파일을 찾을 수 없습니다: {mesh_file}")
        sys.exit(1)
    
    result = analyze_mesh_structure(mesh_file)
    
    if result:
        print(f"\n✅ 분석 완료!")
        print(f"   - 총 {result['num_points']:,}개 점, {result['num_elements']:,}개 요소")
        print(f"   - 높이: {result['z_max'] - result['z_min']:.3f}")

if __name__ == "__main__":
    main()
