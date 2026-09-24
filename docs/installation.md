# AtlasML Installation Guide

## 1. System Requirements

* **Python**: 3.9, 3.10, 3.11, or 3.12.
* **Operating System**: Linux, macOS, or Windows.
* **Architecture**: x86_64, ARM64 (Apple Silicon).

---

## 2. Standard Installation

Clone the repository and install AtlasML into your active Python environment:

```bash
git clone https://github.com/atlasml/atlasml.git
cd atlas_ml
pip install -e .
```

---

## 3. Optional Dependency Groups

AtlasML provides modular optional dependencies depending on your workload:

### Machine Learning and Data Science Dependencies

To run the built-in example pipelines (Pandas, Scikit-Learn, SHAP, NumPy):

```bash
pip install -e ".[ml]"
```

### Testing Suite Dependencies

To run the full pytest unit and integration test suite:

```bash
pip install -e ".[dev]"
```

### PDF Compilation Dependencies

To generate the reference guide PDF:

```bash
pip install -e ".[docs]"
# or directly:
pip install reportlab
```

### Complete Environment Setup

```bash
pip install -r requirements.txt
```

---

## 4. Verifying Installation

Verify that the CLI command `atlasml` is registered:

```bash
atlasml --help
```

You should see:

```text
usage: atlasml [-h] {run,validate,visualize} ...

AtlasML: Modular, Recipe-Driven Machine Learning Pipeline Framework.
```
