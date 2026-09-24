# AtlasML Installation & Environment Setup Guide

## 1. System Hardware Specifications

To run AtlasML alongside the full data science, deep learning, explainability, and computer vision stack, ensure your system meets the following hardware profiles:

### 1.1 Minimum System Requirements (Tabular ML & CPU Workloads)
* **Operating System**: Windows 10/11 (64-bit), Ubuntu 20.04/22.04 LTS, or macOS 12+
* **Processor (CPU)**: Quad-Core (4 physical cores) Intel Core i5 / AMD Ryzen 5 or Apple Silicon (M1/M2/M3)
* **System RAM**: **16 GB RAM** (TensorFlow, PyTorch, and TSFresh feature extraction require $\ge$ 16 GB to prevent out-of-memory crashes)
* **Free Disk Space**: **15 GB** available SSD storage
* **Architecture**: 64-bit x86_64 or ARM64

### 1.2 Recommended System Requirements (Deep Learning, Computer Vision & Time Series)
* **Processor (CPU)**: 8+ physical cores (Intel Core i7/i9 12th+ Gen, AMD Ryzen 7/9 5000+ Series)
* **System RAM**: **32 GB RAM** or higher
* **Dedicated GPU**: NVIDIA GeForce RTX 3060 / 4060 or higher (8+ GB VRAM)
* **GPU Drivers & CUDA**: NVIDIA Driver $\ge$ 535 + CUDA Toolkit 12.x + cuDNN
* **Storage**: **30+ GB** NVMe M.2 SSD storage

---

## 2. Standard Installation

Clone the repository and install AtlasML into your active Python 3.11 environment:

```bash
git clone https://github.com/jaishk/atlas_ml.git
cd atlas_ml
pip install -e .
```

---

## 3. Installing Full Stack from `requirements.txt`

The repository provides a pre-configured `requirements.txt` containing AtlasML core dependencies, testing libraries, PDF generation engine, deep learning (TensorFlow, PyTorch), explainability (SHAP, LIME), time series (Stumpy, TSFresh), and JupyterLab:

```bash
# 1. Create and activate a clean Python 3.11 virtual environment
python -m venv .venv

# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

# 2. Upgrade core packaging tools
python -m pip install --upgrade pip setuptools wheel

# 3. Install all dependencies
pip install -r requirements.txt

# 4. Install AtlasML in editable mode
pip install -e .
```

---

## 4. Modular Installation (pyproject.toml)

If you only need specific sub-components of the framework:

```bash
# Core framework only
pip install -e .

# Core + Standard ML (NumPy, Pandas, Scikit-Learn, SHAP)
pip install -e ".[ml]"

# Core + Pytest Test Suite
pip install -e ".[dev]"

# Core + Reference Guide PDF Generator
pip install -e ".[docs]"
```

---

## 5. Verifying Installation

Verify that the CLI command `atlasml` is registered:

```bash
atlasml --help
```

You should see:

```text
usage: atlasml [-h] {run,validate,visualize} ...

AtlasML: Modular, Recipe-Driven Machine Learning Pipeline Framework.
```

Run the test suite to verify full environment compatibility:

```bash
python -m pytest tests -v
```
