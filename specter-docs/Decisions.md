# Specter AI Architecture Decision Records (ADR)

This file tracks the critical design decisions made during the lifecycle of the Specter project.

---

## ADR 001: Monorepo Architecture
*   **Status**: Approved
*   **Context**: The project combines backend, frontend, desktop, mobile wrappers, CLI tools, and Python ML pipelines. Managing these in separate repos creates dependency desynchronization.
*   **Decision**: Consolidate into a single monorepo using npm Workspaces for JavaScript/TypeScript packages, and separate directory layouts for Python.
*   **Consequences**: Single repository commit logs, unified build steps, easy developer workspace bootstrap.

---

## ADR 002: Local LLM Execution using Ollama
*   **Status**: Approved
*   **Context**: Developer setups need fully private, cost-free LLM execution during initial prototyping.
*   **Decision**: Leverage Ollama running locally as the primary model host.
*   **Consequences**: Developer machines must have Ollama daemon running. Models are stored locally, preventing network API dependencies.
