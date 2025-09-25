# 📁 Data Directory

This directory contains mesh files for processing with LLM-FEM-Toolkit.

## 📋 Directory Structure

```
data/
├── README.md              # This file
├── samples/               # Small sample files (included in repo)
│   ├── cube.nas          # Simple cube mesh
│   └── beam.stl          # Basic beam structure
├── *.nas                 # Your Nastran files (gitignored)
├── *.stl                 # Your STL files (gitignored)
└── *.msh                 # Generated mesh files (gitignored)
```

## 🔄 Supported File Formats

### Input Formats
- **`.nas`** - Nastran format (common CAD export)
- **`.stl`** - STereoLithography (3D printing standard)
- **`.bdf`** - Bulk Data File (Nastran variant)
- **`.inp`** - Abaqus input format

### Output Formats
- **`.msh`** - HEC-MW/FrontISTR format
- **`.pvtu`** - ParaView visualization format
- **`.res.*`** - FrontISTR result files

## 📝 Usage Instructions

### Adding Your Files
1. Copy your mesh files to this directory
2. Run conversion: `python ../ai_converters/main.py "your_file.nas를 변환해"`
3. Results will be saved to `../results/` directory

### Example Commands
```bash
# Convert single file
python ../ai_converters/main.py "cylinder.nas를 변환해"

# Run full analysis
python ../ai_converters/main.py "bracket.stl을 전체 과정 실행해줘"

# List available files
python ../ai_converters/main.py "파일 목록을 보여줘"
```

## 🎯 Sample Files

Small sample files are included in the `samples/` directory for testing:

- **cube.nas**: Simple 8-node cube (< 1KB)
- **beam.stl**: Basic beam structure (< 10KB)

These files are small enough to be included in the repository and serve as:
- Quick functionality tests
- Examples for new users
- Regression testing data

## ⚠️ Important Notes

### File Size Considerations
- Large mesh files (> 1MB) are automatically gitignored
- Keep sample files small (< 100KB) for repository efficiency
- Use external storage for large datasets

### File Naming
- Use descriptive names: `cylinder_fine_mesh.nas`
- Avoid spaces: use underscores or hyphens
- Include relevant metadata in filename when possible

### Organization Tips
```
# Good organization
data/
├── automotive/
│   ├── engine_block.nas
│   └── suspension_arm.stl
├── aerospace/
│   ├── wing_structure.nas
│   └── fuselage_section.stl
└── mechanical/
    ├── gear_assembly.nas
    └── bearing_housing.stl
```

## 🔧 Troubleshooting

### Common Issues

1. **File not found**
   ```bash
   # Check file exists
   ls -la *.nas
   
   # Verify filename in command
   python ../ai_converters/main.py "exact_filename.nas를 변환해"
   ```

2. **Permission denied**
   ```bash
   # Fix file permissions
   chmod 644 *.nas *.stl
   ```

3. **Unsupported format**
   ```bash
   # Check supported formats
   python ../ai_converters/main.py "도움말"
   ```

### File Validation
```bash
# Check file integrity
file your_mesh.nas    # Should show ASCII text
head -10 your_mesh.nas # Should show mesh headers

# Verify mesh structure
python ../ai_converters/tools/quick_check.py info your_mesh.nas
```

## 📊 Performance Tips

### File Size Guidelines
- **Small** (< 1MB): Near-instant processing
- **Medium** (1-10MB): Few seconds processing
- **Large** (10-100MB): 1-5 minutes processing
- **Very Large** (> 100MB): Consider mesh simplification

### Memory Usage
- Each 10MB mesh file uses ~50-100MB RAM during processing
- Monitor system resources for large files
- Close other applications if memory is limited

## 🚀 Advanced Usage

### Batch Processing
```bash
# Convert all .nas files
for file in *.nas; do
    echo "Processing $file..."
    python ../ai_converters/main.py "${file}를 변환해"
done
```

### Custom Scripts
```python
# Python script for batch processing
import os
import subprocess

data_dir = "/path/to/data"
for file in os.listdir(data_dir):
    if file.endswith('.nas'):
        cmd = f"python ../ai_converters/main.py '{file}를 변환해'"
        subprocess.run(cmd, shell=True)
```

## 📞 Support

If you encounter issues with your mesh files:

1. Check the [troubleshooting guide](../docs/troubleshooting.md)
2. Verify file format compatibility
3. Test with sample files first
4. Report issues with file format details

---

**Note**: Large files in this directory are automatically excluded from git commits. See `.gitignore` for details.
