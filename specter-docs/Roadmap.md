# Specter AI Project Roadmap

This document outlines the milestones and sprint timelines for Specter AI development.

---

## Phase 0: Foundation (Current)
- [x] Establish Monorepo directory structure.
- [x] Validate host system dependencies (Node.js, Docker, Ollama, Python).
- [x] Configure base Workspace settings and TypeScript configs.
- [x] Deploy project skeletons and foundational documentation.

---

## Phase 1: Core Kernel (Sprint 1)
- [ ] Implement the core agent engine inside `specter-core`.
- [ ] Establish WebSocket event broker.
- [ ] Write CLI bindings in `specter-tools` for configuration management.
- [ ] Setup initial sqlite schema for agent configurations.

---

## Phase 2: User Interfaces (Sprint 2)
- [ ] Implement live graphs and terminal stream inside `specter-dashboard`.
- [ ] Package Electron build for `specter-desktop`.
- [ ] Configure Expo development environment for `specter-mobile`.

---

## Phase 3: AI Inference & Fine-tuning (Sprint 3)
- [ ] Integrate FastAPI server in `specter-models` with local Ollama models.
- [ ] Write fine-tuning boilerplate for model parameter adjustments.
- [ ] Launch full system integration tests.
