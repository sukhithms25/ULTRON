# Specter AI Kernel Architecture Documentation

This document describes the design specifications, responsibilities, data contracts, and expansion paths for the `specter-core` Python kernel modules.

---

## 1. Module: `config`
*   **Responsibility**: Loads settings (models, database connection strings, logger thresholds, profiles) from env and configurations.
*   **Inputs**: Environment variables.
*   **Outputs**: Typed settings object matching the `Settings` schema.
*   **Dependencies**: `pydantic`.
*   **Future Extensions**: Add remote configuration loading profiles.

---

## 2. Module: `utils.logging`
*   **Responsibility**: Standardizes log routing for all kernel modules. Replaces console prints with structured stream formatting.
*   **Inputs**: Log messages, target log levels.
*   **Outputs**: Formatted stdout/stderr stream logs.
*   **Dependencies**: Python `logging`, `sys` modules.
*   **Future Extensions**: Integrate log exporters and structured JSON formats.

---

## 3. Module: `events`
*   **Responsibility**: Decouples kernel modules using an event-driven publish-subscribe pattern.
*   **Inputs**: Event types (`EventType` Enums) and payloads.
*   **Outputs**: Notification dispatch to registered observer callbacks.
*   **Dependencies**: `app.utils.logging`.
*   **Future Extensions**: Integrate distributed event brokers (e.g. Redis Pub/Sub).

---

## 4. Module: `tools`
*   **Responsibility**: Defines the abstract `Tool` interface and registry lookup.
*   **Inputs**: Tool classes for registration; command arguments.
*   **Outputs**: Structured dicts representing execution results.
*   **Dependencies**: `app.utils.logging`.
*   **Future Extensions**: Dynamic module loading for runtime tool additions.

---

## 5. Module: `memory`
*   **Responsibility**: Defines the abstract `MemoryProvider` contract (episodic storage) and concrete `WorkingMemory` structures.
*   **Inputs**: Key/value records; short-term context parameters (current goal, active task, files, error lists).
*   **Outputs**: Cached attention states.
*   **Dependencies**: `app.tasks`.
*   **Future Extensions**: Integrate vector databases for semantic retrieval.

---

## 6. Module: `pipeline`
*   **Responsibility**: Routes user requests through 8 swappable pipeline stages (Parser ➔ Validator ➔ Planner ➔ PermissionCheck ➔ ToolSelection ➔ Execution ➔ Memory ➔ Response).
*   **Inputs**: Raw prompt string.
*   **Outputs**: Output response payload.
*   **Dependencies**: `app.utils.logging`.
*   **Future Extensions**: Parallel execution branches and automated rollback stages.

---

## 7. Module: `messages`
*   **Responsibility**: Handles message-driven service-to-service communication using Pydantic models (Command, Query, Event, Response, Error, Notification).
*   **Inputs**: Message schema instances.
*   **Outputs**: Handled results.
*   **Dependencies**: `app.utils.logging`, `pydantic`.
*   **Future Extensions**: Transport layers over RabbitMQ or gRPC.

---

## 8. Module: `tasks`
*   **Responsibility**: Defines the system's core planning schemas. This includes `Task` and `Goal` classes, a DAG-based `TaskGraph` model, and topological sort schedulers (`DependencyScheduler`).
*   **Inputs**: High-level Goals, dependency maps, and priorities.
*   **Outputs**: Topological execution orders.
*   **Dependencies**: `app.utils.logging`.
*   **Future Extensions**: Dynamic path adjustments for real-time task pruning.

---

## 9. Module: `core` (Agent Runtime)
*   **Responsibility**: Coordinates active agent processes, state machines (CREATED ➔ INITIALIZING ➔ READY ➔ RUNNING ➔ WAITING ➔ BLOCKED ➔ FAILED ➔ STOPPED ➔ SHUTDOWN), heartbeats, blackboard registries, and hardware resource footprint tracking.
*   **Inputs**: Agent definitions, posted parameters, allocation requests.
*   **Outputs**: Heartbeat stats, registered blackboard variables, resource availability indices.
*   **Dependencies**: `app.utils.logging`, `app.config`, `app.permissions`, `app.context`.
*   **Future Extensions**: Inter-agent blackboard negotiations and containerized agent sandbox environments.

---

## 10. Module: `execution`
*   **Responsibility**: Coordinates execution loops and manages task failures via the `RecoveryEngine` (Retry, Swap Tool, Escalate, Abort policies).
*   **Inputs**: Plan steps.
*   **Outputs**: Telemetry metrics and final outcomes.
*   **Dependencies**: `app.utils.logging`, `app.tasks`, `app.events`.
*   **Future Extensions**: Automated fallback agents allocations.
