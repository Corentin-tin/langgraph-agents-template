# Initialize a LangGraph Project

## Install LangGraph

```bash
conda create -n langGraph python=3.11
conda activate langGraph
pip install --upgrade "langgraph-cli[inmem]"   
```

## Copy LangGraph Project Template

```bash
langgraph new project_name --template new-langgraph-project-python
```