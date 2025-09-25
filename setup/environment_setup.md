# 🌍 Environment Setup Guide

Complete environment setup for LLM-FEM-Toolkit development and usage.

## 🐍 Python Environment

### 1. Python Version
```bash
# Check Python version (3.8+ required)
python --version
python3 --version

# Install Python 3.8+ if needed
# macOS: brew install python@3.9
# Ubuntu: sudo apt install python3.9
```

### 2. Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv llm-fem-env

# Activate
source llm-fem-env/bin/activate  # Linux/macOS
# llm-fem-env\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### 3. Development Tools
```bash
# Optional: Development dependencies
pip install black flake8 mypy jupyter

# For contributors
pip install pre-commit
pre-commit install
```

## 🔧 System Dependencies

### macOS
```bash
# Essential tools
brew install git cmake

# Optional: For building from source
brew install gcc gfortran openmpi

# ParaView (for visualization)
brew install --cask paraview
```

### Ubuntu/Debian
```bash
# Essential tools
sudo apt update
sudo apt install -y git cmake build-essential

# FrontISTR dependencies
sudo apt install -y gfortran libopenmpi-dev libscalapack-mpi-dev

# ParaView
sudo apt install -y paraview
```

### Windows (WSL recommended)
```bash
# Enable WSL2
wsl --install

# Follow Ubuntu instructions in WSL
```

## 🤖 AI/ML Setup

### 1. Basic Setup
```bash
# Core ML dependencies are in requirements.txt
pip install torch transformers

# For CPU-only (smaller download)
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

### 2. GPU Support (Optional)
```bash
# NVIDIA GPU support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Verify GPU
python -c "import torch; print(torch.cuda.is_available())"
```

### 3. OpenAI Integration (Optional)
```bash
# Install OpenAI
pip install openai

# Set API key
export OPENAI_API_KEY='your-api-key-here'

# Or create .env file
echo "OPENAI_API_KEY=your-api-key-here" > .env
```

## 📁 Directory Structure Setup

```bash
# Recommended project layout
llm-fem-toolkit/
├── data/              # Your mesh files
├── results/           # Generated outputs
├── .env              # Environment variables
└── logs/             # Application logs
```

## 🔍 Verification

### Quick Test
```bash
# System check
python ai_converters/tools/quick_check.py status

# Basic functionality
python ai_converters/main.py "도움말"

# Full pipeline test (if you have mesh files)
python ai_converters/main.py "cylinder.nas를 변환해"
```

### Performance Test
```bash
# Check NLP engines
python -c "
from ai_converters.nlp_engines.enhanced_llm_base import EnhancedLLMBase
nlp = EnhancedLLMBase()
print(f'Active NLP Engine: {nlp.processor_type}')
"

# Memory usage
python ai_converters/tools/test_runner.py
```

## 🚨 Common Issues

### Import Errors
```bash
# Add to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/llm-fem-toolkit"

# Or install in development mode
pip install -e .
```

### Permission Issues
```bash
# Fix file permissions
chmod +x ai_converters/main.py
chmod +x ai_converters/tools/*.py
```

### Memory Issues
```bash
# Reduce model cache
export TRANSFORMERS_CACHE=/tmp/transformers_cache

# Use smaller models
export HF_MODEL_SIZE=small
```

## 📊 Environment Variables

```bash
# Essential
export PYTHONPATH="/path/to/llm-fem-toolkit:$PYTHONPATH"

# Optional optimizations
export TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS=4

# OpenAI (if used)
export OPENAI_API_KEY=your-key

# FrontISTR (if not in PATH)
export FRONTISTR_PATH=/path/to/frontistr/bin

# Custom data location
export LLM_FEM_DATA_DIR=/path/to/your/data
```

## 🔄 Updates

```bash
# Update dependencies
pip install -r requirements.txt --upgrade

# Update git repository
git pull origin main

# Clean cache if needed
pip cache purge
```
