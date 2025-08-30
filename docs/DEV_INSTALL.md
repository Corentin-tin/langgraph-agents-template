# Development Installation Guide

This guide provides comprehensive instructions for setting up the Stromy development environment.

## Prerequisites

- **Python 3.12+** (required: Python 3.12 or higher)
- **Git** (for version control)
- **uv** (Ultra-fast Python package manager) - [Install uv](https://docs.astral.sh/uv/getting-started/installation/)

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/Corentin-tin/Stromy.git
cd Stromy
```

### 2. Create Virtual Environment

#### Option 1: Using uv (Recommended)
```bash
# Create virtual environment with uv
uv venv
source .venv/bin/activate  # On Unix/macOS
# or
.venv\Scripts\activate     # On Windows
```

#### Option 2: Using conda
```bash
# Create virtual environment
conda create -n stromy python=3.12

# Activate virtual environment
conda activate stromy
```

### 3. Install Development Dependencies

#### Option 1: Using uv (Recommended)
```bash
# Install with all optional dependencies (fastest)
uv sync --all-extras

# Or install specific feature sets
uv pip install -e .[document-processing,config,langgraph]

# Or basic installation (development mode)
uv pip install -e .
```

#### Option 2: Using pip
```bash
# Install with all optional dependencies
pip install -e .[full]

# Or install specific feature sets
pip install -e .[document-processing,config,langgraph]

# Or basic installation (development mode)
pip install -e .
```