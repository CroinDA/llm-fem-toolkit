#!/usr/bin/env python3
"""
간단한 LLM Agent
"""

import re
from pathlib import Path
from typing import Dict, Optional

class SimpleLLM:
    """간단한 LLM 기반 명령 분석기"""
    
    def __init__(self, model_name: str = "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B"):
        self.model_name = model_name
        self.is_available = True
        self._setup_model()
        
    def _setup_model(self):
        """모델 설정"""
        try:
            from transformers import AutoTokenizer, AutoModelForCausalLM
            from huggingface_hub import login
            
            # HuggingFace 토큰
            hf_token = "토큰입력"
            
            print("🔑 HuggingFace 로그인...")
            login(token=hf_token)
            
            print(f"📁 모델 로드: {self.model_name}")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, token=hf_token)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name, 
                token=hf_token,
                torch_dtype="auto"
            )
            
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            print(f"✅ 모델 준비 완료: {self.model_name}")
            
        except Exception as e:
            print(f"❌ 모델 로드 실패: {e}")
            self.is_available = False
    
    def process_natural_language(self, user_input: str) -> Dict:
        """자연어 명령 분석"""
        user_lower = user_input.lower()
        
        # 파일 찾기
        source_file = self._find_file(user_input)
        
        # 명령 분석
        if any(word in user_lower for word in ['변환하고', '해석하고', '시각화', '전체', 'full']):
            command = 'full_process'
        elif any(word in user_lower for word in ['변환', 'convert']):
            command = 'convert'
        elif any(word in user_lower for word in ['해석', 'simulate']):
            command = 'simulate'
        elif any(word in user_lower for word in ['시각화', 'visualize']):
            command = 'visualize'
        elif any(word in user_lower for word in ['목록', 'list']):
            command = 'list'
        else:
            command = 'unknown'
        
        return {
            'command': command,
            'source_file': source_file,
            'confidence': 0.9
        }
    
    def _find_file(self, user_input: str) -> Optional[str]:
        """파일 찾기"""
        # 파일명 패턴 찾기
        file_pattern = r'[\w가-힣_.-]+\.(nas|stl|msh|inp|vtk|pvtu)'
        matches = re.findall(file_pattern, user_input, re.IGNORECASE)
        
        if matches:
            filename = matches[0]
            return filename
        
        # 키워드 기반 파일 찾기
        if 'cylinder' in user_input.lower():
            return 'cylinder_comsol_mesh.nas'
        
        return None
    
    def list_files(self) -> list:
        """파일 목록"""
        return ["cylinder_comsol_mesh.nas", "sphere_comsol_mesh.nas"]
