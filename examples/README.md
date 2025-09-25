# 📚 Examples

This directory contains practical examples for using LLM-FEM-Toolkit.

## 🚀 Quick Start Examples

### Basic Usage
```bash
# Run basic examples
python basic_usage.py

# Interactive mode
python ../ai_converters/main.py
```

### Command Line Examples
```bash
# Help and information
python ../ai_converters/main.py "도움말"
python ../ai_converters/main.py "파일 목록"

# File conversion (replace with your files)
python ../ai_converters/main.py "cylinder.nas를 변환해"
python ../ai_converters/main.py "bracket.stl을 msh로 바꿔줘"

# FEM analysis
python ../ai_converters/main.py "cylinder.msh를 해석해줘"
python ../ai_converters/main.py "메시를 frontistr로 계산해"

# Visualization
python ../ai_converters/main.py "결과를 보여줘"
python ../ai_converters/main.py "paraview로 시각화해"

# Full pipeline
python ../ai_converters/main.py "cylinder.nas를 전체 과정 실행해줘"
```

## 📁 Example Data

To get started, you'll need some mesh files in the `data/` directory:

### Supported Formats
- **Input**: `.nas` (Nastran), `.stl` (STL)
- **Intermediate**: `.msh` (FrontISTR format)
- **Output**: `.pvtu` (ParaView), `.res.*` (FrontISTR results)

### Sample Data Structure
```
data/
├── cylinder.nas          # Simple cylinder
├── bracket.stl          # Complex bracket
├── sphere.nas           # Basic sphere
└── samples/             # Small sample files
    ├── cube.nas
    └── beam.stl
```

## 🔄 Workflow Examples

### 1. Simple Conversion
```python
from ai_converters.core.llm import LLMProcessor

processor = LLMProcessor()
result = processor.process_command("cylinder.nas를 변환해")
print(result)
```

### 2. Batch Processing
```bash
# Convert all .nas files
for file in data/*.nas; do
    python ai_converters/main.py "$(basename $file)를 변환해"
done
```

### 3. Analysis Pipeline
```bash
# Full workflow
python ai_converters/main.py "cylinder.nas를 전체 과정 실행해줘"

# Step by step
python ai_converters/main.py "cylinder.nas를 변환해"
python ai_converters/main.py "cylinder_converted.msh를 해석해줘"
python ai_converters/main.py "결과를 보여줘"
```

## 🧪 Testing Examples

### System Check
```bash
# Check system status
python ai_converters/tools/quick_check.py status

# Run basic tests
python ai_converters/tools/test_runner.py
```

### Performance Testing
```bash
# Test different NLP engines
python -c "
from ai_converters.nlp_engines.enhanced_llm_base import EnhancedLLMBase
nlp = EnhancedLLMBase()
print(f'Engine: {nlp.processor_type}')
"
```

## 🎯 Advanced Examples

### Custom Integration
```python
# Custom workflow
from ai_converters.handlers.converter_handler import ConverterHandler
from ai_converters.handlers.analysis_handler import AnalysisHandler

converter = ConverterHandler()
analyzer = AnalysisHandler()

# Convert
success, path, info = converter.convert_file("cylinder.nas")
if success:
    print(f"Converted: {path}")
    
    # Analyze
    result = analyzer.analyze_mesh_file(path)
    print(f"Analysis: {result}")
```

### API Integration
```python
# Use as library
import sys
sys.path.append('ai_converters')

from core.llm import LLMProcessor

class FEMWorkflow:
    def __init__(self):
        self.processor = LLMProcessor()
    
    def convert_and_analyze(self, filename):
        # Convert
        convert_result = self.processor.process_command(f"{filename}를 변환해")
        
        # Analyze if conversion successful
        if "✅" in convert_result:
            msh_file = filename.replace('.nas', '_converted.msh')
            analysis_result = self.processor.process_command(f"{msh_file}를 해석해줘")
            return convert_result, analysis_result
        
        return convert_result, None

# Usage
workflow = FEMWorkflow()
convert_result, analysis_result = workflow.convert_and_analyze("cylinder.nas")
```

## 🚨 Troubleshooting

### Common Issues

1. **"Module not found"**
   ```bash
   export PYTHONPATH="${PYTHONPATH}:$(pwd)/ai_converters"
   ```

2. **"No data files"**
   ```bash
   # Add sample files to data/ directory
   # Or check with: ls data/
   ```

3. **"FrontISTR not found"**
   ```bash
   # Check installation
   which fistr1
   # See setup/frontistr_install.md
   ```

4. **Memory issues**
   ```bash
   # Use smaller models
   export TRANSFORMERS_CACHE=/tmp/cache
   ```

## 📖 More Examples

- Check `../ai_converters/tools/` for utility examples
- See `../docs/` for detailed documentation
- Visit GitHub repository for community examples
