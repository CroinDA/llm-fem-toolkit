# 🤖 LLM-FEM-Toolkit

> AI-powered natural language interface for FEM mesh conversion and analysis

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![FrontISTR](https://img.shields.io/badge/FrontISTR-Compatible-orange)](https://frontistr.com)

## 🌟 Features

- 🗣️ **Natural Language Interface**: Korean/English commands
- 🔄 **Multi-Format Conversion**: `.nas`, `.stl` → `.msh`
- ⚙️ **Automated FEM Analysis**: FrontISTR integration
- 🎨 **Smart Visualization**: ParaView automation
- 🧠 **Multiple NLP Engines**: Enhanced/OpenAI/Basic options
- 📊 **Intelligent Meshing**: Automatic boundary condition detection

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- [FrontISTR](https://frontistr.com) (see [installation guide](setup/frontistr_install.md))
- ParaView (optional, for visualization)

### Installation
```bash
git clone https://github.com/your-username/llm-fem-toolkit.git
cd llm-fem-toolkit
pip install -r requirements.txt
```

### Basic Usage
```bash
# Convert mesh files
python ai_converters/main.py "cylinder.nas를 변환해"

# Run full analysis pipeline
python ai_converters/main.py "실린더 파일을 전체 과정 실행해줘"

# Visualize results
python ai_converters/main.py "결과를 보여줘"

# Get help
python ai_converters/main.py "도움말"
```

## 📋 Supported Commands

### 🔄 Conversion
```
"cylinder.nas를 변환해"
"실린더 파일을 msh로 바꿔줘"
"cap 파일 변환"
```

### ⚙️ Analysis
```
"cylinder.msh를 해석해줘"
"실린더 메시를 frontistr로 계산해"
"해석 실행"
```

### 🎨 Visualization
```
"결과를 보여줘"
"paraview로 시각화해"
"그림으로 그려줘"
```

### 🚀 Full Pipeline
```
"cylinder.nas를 처음부터 끝까지 해줘"
"전체 과정 실행"
"완전히 처리해"
```

## 🏗️ Architecture

```
llm-fem-toolkit/
├── ai_converters/           # 🧠 Core AI system
│   ├── main.py             # Main entry point
│   ├── core/               # Core processing logic
│   ├── handlers/           # Function-specific modules
│   ├── nlp_engines/        # Natural language processing
│   ├── tools/              # Development utilities
│   └── utilities/          # Mesh processing utilities
├── data/                   # 📁 Test data (gitignored)
├── results/                # 📊 Output results (gitignored)
├── setup/                  # 🔧 Installation guides
├── examples/               # 📚 Usage examples
└── docs/                   # 📖 Documentation
```

## 🧠 NLP Engines

### 🌟 Enhanced Engine (Recommended)
- **Auto-selection**: Chooses best available engine
- **Multi-method**: Pattern matching + LLM + embeddings
- **Fallback**: Graceful degradation

### 🚀 OpenAI Engine (Highest Performance)
```bash
export OPENAI_API_KEY='your-api-key'
python ai_converters/main.py "convert my mesh files"
```

### 🧪 Improved Engine (Free, Offline)
- **Multiple approaches**: HuggingFace + pattern matching
- **Typo tolerance**: Handles common mistakes
- **File suggestions**: Smart recommendations

## 📊 Performance Comparison

| Engine | Accuracy | Speed | Cost | Offline |
|--------|----------|-------|------|---------|
| OpenAI | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 💰💰💰 | ❌ |
| Enhanced | ⭐⭐⭐⭐ | ⭐⭐ | 무료 | ✅ |
| Basic | ⭐⭐ | ⭐⭐⭐⭐⭐ | 무료 | ✅ |

## 🛠️ Development Tools

```bash
# System status check
python ai_converters/tools/quick_check.py status

# Run tests
python ai_converters/tools/test_runner.py

# Performance monitoring
python ai_converters/tools/quick_check.py results
```

## 🔧 Configuration

### Environment Variables
```bash
# OpenAI integration (optional)
export OPENAI_API_KEY='your-key'

# Tokenizer optimization
export TOKENIZERS_PARALLELISM=false

# FrontISTR path (if not in PATH)
export FRONTISTR_PATH='/path/to/frontistr'
```

### Advanced Settings
See [configuration guide](docs/configuration.md) for detailed options.

## 📚 Examples

### Basic Workflow
```python
from ai_converters.core.llm import LLMProcessor

processor = LLMProcessor()
result = processor.process_command("cylinder.nas를 변환해")
print(result)
```

### Batch Processing
```bash
# Process multiple files
for file in *.nas; do
    python ai_converters/main.py "${file}를 변환해"
done
```

## 🧪 Testing

```bash
# Quick system test
python ai_converters/tools/quick_check.py test

# Comprehensive test suite
python -m pytest tests/

# Performance benchmarks
python tests/benchmark.py
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m '✨ Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](docs/contributing.md) for detailed guidelines.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **FrontISTR Team**: For the excellent open-source FEM solver
- **ADVENTURE Project**: For FEM ecosystem development
- **Hugging Face**: For transformer models and tools
- **MEK-lab**: For project inspiration and requirements

## 📞 Support

- 📧 Email: your-email@example.com
- 🐛 Issues: [GitHub Issues](https://github.com/your-username/llm-fem-toolkit/issues)
- 📖 Docs: [Documentation](docs/)

---

**Made with ❤️ for the FEM community**