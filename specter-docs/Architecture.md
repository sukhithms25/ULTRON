# Specter AI System Architecture

This document describes the high-level architecture of the Specter AI platform.

---

## 1. High-Level Overview

Specter AI is structured as a monorepo containing multiple modules:
- **specter-core**: The core Node.js backend executing the agent orchestrator kernel.
- **specter-dashboard**: A responsive web GUI to monitor telemetry and manage agents.
- **specter-desktop**: Electron wrapper compiling a desktop container for local use.
- **specter-mobile**: React Native (Expo) companion for status alerts.
- **specter-docs**: Static-site documentation and CLI playgrounds.
- **specter-models**: Python-based machine learning workspace for LLM fine-tuning and inference.
- **specter-tools**: Command-line developer SDK and configuration manager.

```
                  +-------------------+
                  |  specter-desktop  |
                  +---------+---------+
                            | (embeds)
                            v
+----------------+   +------+------------+   +-----------------+
| specter-mobile |-->| specter-dashboard |<--|  specter-docs   |
+-------+--------+   +------+------------+   +-----------------+
        |                   | (REST/WS)
        |                   v
        |            +------+------------+
        +----------->|   specter-core    |<-- [specter-tools CLI]
                     +------+------------+
                            | (gRPC/IPC)
                            v
                     +------+------------+
                     |  specter-models   |
                     +-------------------+
```

---

## 2. Kernel Engine (specter-core)

The Core Kernel is designed using an **Event-Driven Agent Architecture**. It handles:
- **WebSocket Gateway**: Ingests real-time telemetry from executing agents.
- **Agent Sandbox Router**: Manages local processes or Docker containers running specific tasks.
- **SQLite Database**: Persists configurations, logs, and audit trails.

---

## 3. Inference Layer (specter-models)

Models are encapsulated inside a FastAPI server that acts as a bridge to local Ollama servers or remote inference endpoints.
- Supported providers: Ollama (local), HuggingFace (transformers), OpenAI (remote).
