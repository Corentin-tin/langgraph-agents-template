# Development Installation Guide

This guide provides comprehensive instructions for setting up the Stromy development environment.

## Prerequisites

- **Python 3.11+** (recommended: Python 3.11-3.12)
- **Git** (for version control)
- **pip** (Python package manager)

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/Corentin-tin/Stromy.git
cd Stromy
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
conda create -n stromy python=3.12

# Activate virtual environment
conda activate stromy
```

### 3. Install Development Dependencies

```bash
# Install with all optional dependencies (recommended)
pip install -e .[full]

# Or install specific feature sets
pip install -e .[document-processing,config,langgraph]

# Or basic installation (development mode)
pip install -e .
```