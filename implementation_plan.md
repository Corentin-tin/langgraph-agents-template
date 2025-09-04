# Implementation Plan: Transforming Stromy to LangGraph Agents Template Repository

## Project Overview

Transform the existing Stromy repository from a project management and workflow system to a clean, well-documented template repository for developing LangGraph-based AI agents with Chainlit integration.

## Current State Analysis

### What to Keep (Agent Development Focus)
- **Core Agent Templates**: 5 working agent examples in `src/agents/general/`
- **Agent Wrappers**: Chainlit integration patterns in `src/chainlit_app/agent_wrappers/`
- **Chainlit Application**: Web interface framework in `src/chainlit_app/`
- **Utility Functions**: Core utilities in `src/utils/` (document loading, database operations, prompt loading)
- **LangGraph Configuration**: `langgraph.json` agent definitions
- **Agent Development Guidelines**: `AGENT_DEVELOPMENT.md` documentation

### What to Remove/Update (Project Management References)
- **Stromy-specific Branding**: Remove references to report/analysis generation
- **CLI Tools**: Remove project scaffolding CLI (`stromy` command)
- **Project Templates**: Remove business-specific templates (issue_analysis, media_analysis, web_sourcing)
- **Workflow References**: Remove multi-agent workflow concepts
- **Project Structure**: Remove project creation and initialization logic
- **Business Logic**: Remove domain-specific processing

## Implementation Tasks

### Phase 1: Repository Cleanup and Rebranding

#### 1.1 Update Repository Metadata
- [ ] **Update `README.md`**
  - Change title to "LangGraph Agents Template Repository"
  - Focus on agent development and Chainlit integration
  - Remove project management and business workflow references
  - Update description, features, and use cases
  - Add clear agent development workflow
  - Update installation instructions for template usage

- [ ] **Update `pyproject.toml`**
  - Change project name from "stromy" to "langgraph-agents-template"
  - Update description to focus on agent templates
  - Remove CLI entry points (`stromy` command)
  - Clean up dependencies - remove unused packages
  - Update keywords to focus on agents, templates, langgraph
  - Remove unnecessary optional dependencies

- [ ] **Update `langgraph.json`**
  - Ensure all agent paths are correct after restructuring
  - Remove references to removed agents/workflows

#### 1.2 Documentation Updates
- [ ] **Update `AGENT_DEVELOPMENT.md`**
  - Remove Stromy framework references
  - Focus on template usage and agent development patterns
  - Update examples to use new structure
  - Add template customization guidelines

- [ ] **Create `TEMPLATE_USAGE.md`**
  - Guide for using the repository as a template
  - How to clone and customize for new projects
  - Agent development workflow
  - Chainlit integration patterns

- [ ] **Update `chainlit.md`**
  - Create welcome message for agents template
  - Add agent selection and usage instructions

- [ ] **Remove/Update `CLAUDE.md`**
  - Remove Stromy-specific content
  - Replace with agent template documentation

### Phase 2: Code Structure Cleanup

#### 2.1 Remove CLI and Project Management Code
- [ ] **Remove CLI Infrastructure**
  - Delete CLI-related files (if any exist in current structure)
  - Remove project initialization logic
  - Remove document processing CLI commands
  - Remove schema visualization CLI (keep as utility if useful)

- [ ] **Clean up `src/utils/`**
  - Keep: `document_loading.py`, `database_operations.py`, `prompt_loader.py`
  - Keep: `template_processing.py` (rename to `prompt_processing.py`)
  - Remove: Project-specific utilities
  - Remove: CLI-related utilities
  - Update: Remove Stromy references in docstrings and comments

#### 2.2 Update Agent Structure
- [ ] **Standardize Agent Templates**
  - Ensure all 5 agents follow consistent structure
  - Update docstrings to focus on template usage
  - Remove business-specific logic
  - Add clear template customization points

- [ ] **Update Agent Wrappers**
  - Clean up Chainlit wrapper implementations
  - Remove business-specific configurations
  - Focus on generic agent interaction patterns
  - Add template customization guidelines

#### 2.3 Configuration Cleanup
- [ ] **Update `src/chainlit_app/config/agents_config.yaml`**
  - Remove business-specific agent descriptions
  - Focus on agent capabilities and patterns
  - Update to reflect template nature
  - Add customization examples

### Phase 3: Documentation and Examples

#### 3.1 Create Template Documentation
- [ ] **Agent Templates Guide**
  - Document each of the 5 agent templates
  - Explain when to use each template
  - Provide customization examples
  - Show LangGraph patterns used

- [ ] **Chainlit Integration Guide**
  - How to integrate new agents with Chainlit
  - Wrapper pattern documentation
  - UI customization examples
  - Session management patterns

- [ ] **Quick Start Guide**
  - Step-by-step template usage
  - Creating your first custom agent
  - Testing and deployment workflow

#### 3.2 Example Implementations
- [ ] **Add Template Customization Examples**
  - Show how to modify existing agents
  - Demonstrate common patterns
  - Provide before/after comparisons

- [ ] **Create Developer Workflow Examples**
  - Git workflow for template usage
  - Development and testing patterns
  - Deployment strategies

### Phase 4: Dependencies and Configuration

#### 4.1 Dependency Cleanup
- [ ] **Review and Clean Dependencies**
  - Remove unused dependencies from `pyproject.toml`
  - Keep only agent-development-related packages
  - Ensure all remaining dependencies are necessary
  - Update version constraints appropriately

- [ ] **Optional Dependencies Review**
  - Keep useful optional extras (chainlit, document-processing, dev)
  - Remove business-specific extras
  - Add template-specific extras if needed

#### 4.2 Environment Configuration
- [ ] **Update `.env` Template**
  - Provide template for required environment variables
  - Focus on agent development needs
  - Remove business-specific configurations

- [ ] **Add Development Configuration**
  - Pre-commit hooks for code quality
  - Testing configuration
  - Linting and formatting setup

### Phase 5: Testing and Validation

#### 5.1 Template Validation
- [ ] **Test Agent Templates**
  - Verify all 5 agents work independently
  - Test Chainlit integration for each agent
  - Validate LangGraph configurations

- [ ] **Documentation Testing**
  - Verify all documentation is accurate
  - Test quick start guide
  - Validate example code

#### 5.2 Template Usage Testing
- [ ] **Create Test Implementation**
  - Use template to create a new agent
  - Document any issues or improvements needed
  - Validate the development workflow

### Phase 6: Final Polish

#### 6.1 Repository Organization
- [ ] **File Structure Review**
  - Ensure clean, logical organization
  - Remove any remaining business logic
  - Verify all paths and imports are correct

- [ ] **Naming Consistency**
  - Ensure consistent naming throughout
  - Remove Stromy references from code
  - Use generic, template-appropriate names

#### 6.2 Release Preparation
- [ ] **Version Management**
  - Reset version to 1.0.0 for template release
  - Update changelog
  - Prepare release notes

- [ ] **License and Attribution**
  - Verify license is appropriate for template use
  - Update copyright and attribution
  - Add contribution guidelines

## Target Repository Structure

```
langgraph-agents-template/
├── README.md                              # Template repository documentation
├── TEMPLATE_USAGE.md                      # How to use as template
├── AGENT_DEVELOPMENT.md                   # Agent development guidelines
├── chainlit.md                           # Chainlit welcome message
├── pyproject.toml                        # Clean dependencies
├── langgraph.json                        # Agent configurations
├── .env.template                         # Environment template
├── public/                               # Static assets
│   └── icons/                           # Agent icons
├── src/
│   ├── agents/                          # Agent templates
│   │   └── general/                     # 5 agent templates
│   │       ├── react_agent/            # Tool-calling agent
│   │       ├── retrieval_agent/        # RAG agent
│   │       ├── memory_agent/            # Memory-enabled agent
│   │       ├── data_enrichment_agent/   # Data processing agent
│   │       └── new_simple_agent/        # Basic template
│   ├── chainlit_app/                    # Chainlit integration
│   │   ├── app.py                       # Main application
│   │   ├── agent_wrappers/              # Agent wrapper patterns
│   │   ├── config/                      # Configuration
│   │   └── utils/                       # Chainlit utilities
│   └── utils/                           # Shared utilities
│       ├── document_loading.py          # Document processing
│       ├── database_operations.py       # Data persistence
│       ├── prompt_loader.py             # Dynamic prompts
│       └── template_processing.py       # Template utilities
├── examples/                            # Usage examples
├── docs/                               # Additional documentation
└── tests/                              # Template tests
```

## Success Criteria

1. **Clean Template**: Repository contains only agent development code
2. **Clear Documentation**: Comprehensive guides for template usage
3. **Working Examples**: All 5 agent templates function correctly
4. **Chainlit Integration**: Full web interface integration
5. **Developer Experience**: Easy to clone, customize, and extend
6. **No Business Logic**: All domain-specific code removed
7. **Consistent Patterns**: All agents follow same structure
8. **Modern Dependencies**: Clean, minimal dependency set

## Timeline Estimate

- **Phase 1-2**: 2-3 days (cleanup and restructuring)
- **Phase 3**: 2-3 days (documentation)
- **Phase 4**: 1 day (dependencies)
- **Phase 5**: 1-2 days (testing)
- **Phase 6**: 1 day (polish)

**Total**: 7-10 days for complete transformation

## Next Steps

1. Begin with Phase 1.1 - Update README.md to reflect new purpose
2. Continue with systematic cleanup of project management references
3. Focus on maintaining agent functionality while removing business logic
4. Prioritize documentation to make template easy to use
5. Test thoroughly to ensure template works for new users