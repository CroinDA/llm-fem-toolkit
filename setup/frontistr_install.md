# 🔧 FrontISTR Installation Guide

This guide helps you install FrontISTR for use with LLM-FEM-Toolkit.

## 🎯 Quick Install (Recommended)

### macOS
```bash
# Using Homebrew (if available)
brew install frontistr

# Or download pre-built binary
curl -L https://frontistr.com/download/latest/macos -o frontistr
chmod +x frontistr
sudo mv frontistr /usr/local/bin/
```

### Ubuntu/Debian
```bash
# Install dependencies
sudo apt update
sudo apt install -y cmake build-essential gfortran libopenmpi-dev

# Download and compile
git clone https://github.com/FrontISTR/FrontISTR.git
cd FrontISTR
mkdir build && cd build
cmake ..
make -j$(nproc)
sudo make install
```

### Windows
```bash
# Using Windows Subsystem for Linux (WSL)
# Follow Ubuntu instructions above

# Or download Windows binary
# Visit: https://frontistr.com/download/windows
```

## 🔍 Verify Installation

```bash
# Check if FrontISTR is available
which fistr1
fistr1 --version

# Test with sample
cd llm-fem-toolkit
python ai_converters/main.py "cylinder.msh를 해석해줘"
```

## 🚨 Troubleshooting

### Common Issues

#### "fistr1: command not found"
```bash
# Add to PATH
export PATH="/path/to/frontistr/bin:$PATH"

# Or create symlink
sudo ln -s /path/to/frontistr/bin/fistr1 /usr/local/bin/fistr1
```

#### Permission denied
```bash
# Fix permissions
chmod +x /path/to/frontistr/bin/fistr1
```

#### MPI issues
```bash
# Install OpenMPI
sudo apt install libopenmpi-dev  # Ubuntu
brew install open-mpi           # macOS
```

## 📋 System Requirements

- **OS**: Linux, macOS, Windows (WSL)
- **Memory**: 4GB+ RAM recommended
- **CPU**: Multi-core recommended for large meshes
- **Disk**: 1GB+ free space

## 🔗 Additional Resources

- [FrontISTR Official Site](https://frontistr.com)
- [User Manual](https://frontistr.com/docs)
- [GitHub Repository](https://github.com/FrontISTR/FrontISTR)
- [Community Forum](https://frontistr.com/forum)
