# 🏗️ Architecture Documentation

## System Overview

LLM-FEM-Toolkit is designed as a modular, extensible system for natural language-driven FEM workflows.

## 🧩 Core Components

### 1. Natural Language Processing Layer
```
nlp_engines/
├── enhanced_llm_base.py    # Auto-selecting engine
├── improved_nlp.py         # Multi-method approach
├── openai_nlp.py          # OpenAI GPT integration
└── llm_base.py            # Basic pattern matching
```

**Responsibilities:**
- Parse natural language commands
- Extract intent and parameters
- Handle multiple languages (Korean/English)
- Provide confidence scoring

### 2. Core Processing Engine
```
core/
└── llm.py                  # Main LLM processor
```

**Responsibilities:**
- Route commands to appropriate handlers
- Manage workflow state
- Handle errors and fallbacks
- Coordinate between modules

### 3. Function Handlers
```
handlers/
├── converter_handler.py    # Mesh conversion
├── analysis_handler.py     # FEM analysis
└── visualization_handler.py # Result visualization
```

**Responsibilities:**
- Execute specific domain functions
- Interface with external tools
- Manage file I/O operations
- Provide detailed feedback

### 4. Utilities and Tools
```
utilities/
├── mesh_converter.py      # Core mesh processing
└── analyze_mesh.py        # Mesh analysis utilities

tools/
├── quick_check.py         # System diagnostics
└── test_runner.py         # Automated testing
```

## 🔄 Data Flow

```mermaid
graph TD
    A[User Input] --> B[NLP Engine]
    B --> C[Command Analysis]
    C --> D[Core Processor]
    D --> E{Command Type}
    
    E -->|convert| F[Converter Handler]
    E -->|analyze| G[Analysis Handler]
    E -->|visualize| H[Visualization Handler]
    E -->|full_process| I[All Handlers]
    
    F --> J[Mesh Utilities]
    G --> K[FrontISTR]
    H --> L[ParaView]
    
    J --> M[Results]
    K --> M
    L --> M
    
    M --> N[User Feedback]
```

## 🔌 Plugin Architecture

### Handler Interface
```python
class BaseHandler(EnhancedLLMBase):
    def handle_command(self, analysis: Dict) -> str:
        """Process specific command type"""
        pass
    
    def validate_input(self, params: Dict) -> bool:
        """Validate command parameters"""
        pass
    
    def get_help(self) -> str:
        """Return help information"""
        pass
```

### NLP Engine Interface
```python
class BaseNLPEngine:
    def process_natural_language(self, text: str) -> Dict:
        """
        Returns:
        {
            'command': str,
            'source_file': str,
            'confidence': float,
            'reasoning': List[str]
        }
        """
        pass
```

## 🧠 NLP Engine Selection

### Decision Tree
```
User Input
    ↓
Check OpenAI API Key
    ↓ (available)
OpenAI Engine (Highest accuracy)
    ↓ (not available)
Check Enhanced Dependencies
    ↓ (available)
Enhanced Engine (Good balance)
    ↓ (fallback)
Basic Pattern Matching (Always works)
```

### Engine Capabilities

| Feature | Basic | Enhanced | OpenAI |
|---------|-------|----------|--------|
| Pattern Matching | ✅ | ✅ | ✅ |
| Typo Tolerance | ❌ | ✅ | ✅ |
| Context Understanding | ❌ | ✅ | ✅ |
| Multiple Languages | Limited | ✅ | ✅ |
| File Suggestions | Basic | Smart | Very Smart |
| Confidence Scoring | Simple | Advanced | Advanced |

## 📁 File Processing Pipeline

### Conversion Workflow
```
Input File (.nas/.stl)
    ↓
Format Detection
    ↓
meshio Reader
    ↓
FrontISTR Format Conversion
    ↓
Quality Validation
    ↓
Output (.msh)
    ↓
Timestamped Results Folder
```

### Analysis Workflow
```
Mesh File (.msh)
    ↓
Mesh Structure Analysis
    ↓
Boundary Condition Generation
    ↓
Control File Creation
    ↓
FrontISTR Execution
    ↓
Results Validation
    ↓
Visualization File Generation
```

## 🔧 Configuration System

### Environment Variables
```bash
# Core settings
PYTHONPATH="/path/to/toolkit"
LLM_FEM_DATA_DIR="/path/to/data"

# NLP engine selection
OPENAI_API_KEY="key"              # Enables OpenAI
TOKENIZERS_PARALLELISM="false"    # HuggingFace optimization

# External tools
FRONTISTR_PATH="/path/to/fistr1"
PARAVIEW_PATH="/path/to/paraview"

# Performance tuning
OMP_NUM_THREADS="4"
TRANSFORMERS_CACHE="/tmp/cache"
```

### Runtime Configuration
```python
class Config:
    # File paths
    DATA_DIR = Path("data")
    RESULTS_DIR = Path("results")
    
    # Processing options
    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
    TIMEOUT_CONVERSION = 300           # 5 minutes
    TIMEOUT_ANALYSIS = 600             # 10 minutes
    
    # NLP settings
    CONFIDENCE_THRESHOLD = 0.5
    MAX_SUGGESTIONS = 5
```

## 🚀 Performance Considerations

### Scalability
- **Memory**: Model caching and cleanup
- **CPU**: Multi-threading for mesh processing
- **Storage**: Timestamped result organization
- **Network**: Optional cloud model usage

### Optimization Strategies
1. **Lazy Loading**: Load models only when needed
2. **Caching**: Cache frequent operations
3. **Parallel Processing**: Mesh operations
4. **Memory Management**: Clear large objects

## 🔐 Security Considerations

### Data Handling
- Local processing by default
- Optional cloud API usage (OpenAI)
- No sensitive data logging
- Secure file path handling

### API Security
- API key environment variables
- Request validation
- Rate limiting considerations
- Error message sanitization

## 🧪 Testing Architecture

### Test Categories
```
tests/
├── unit/              # Component testing
├── integration/       # Workflow testing
├── performance/       # Benchmark testing
└── regression/        # Compatibility testing
```

### Test Data Management
- Small sample files in repository
- Large test files in .gitignore
- Automated test data generation
- CI/CD friendly test suite

## 🔄 Extension Points

### Adding New Commands
1. Extend NLP patterns
2. Create new handler
3. Register in core processor
4. Add tests and documentation

### Adding New File Formats
1. Extend mesh_converter.py
2. Add format detection
3. Implement reader/writer
4. Update documentation

### Adding New NLP Engines
1. Implement BaseNLPEngine interface
2. Add to enhanced_llm_base.py
3. Configure priority order
4. Add configuration options

## 📊 Monitoring and Logging

### Logging Strategy
```python
# Structured logging
logger.info("Command processed", 
    command=cmd, 
    confidence=score, 
    duration=time
)

# Performance metrics
logger.debug("Mesh conversion", 
    input_size=size, 
    output_size=out_size, 
    processing_time=duration
)
```

### Metrics Collection
- Command success rates
- Processing times
- Error frequencies
- User interaction patterns

This architecture enables reliable, extensible, and maintainable FEM workflow automation.
