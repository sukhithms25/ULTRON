# Specter AI Kernel API Specification

This document details the REST API endpoints and WebSocket messages exposed by the `specter-core` kernel.

---

## 1. REST Endpoints

### Get Kernel Status
* **URL**: `/health`
* **Method**: `GET`
* **Response**:
```json
{
  "status": "healthy",
  "service": "specter-core",
  "timestamp": "2026-07-18T00:00:00Z"
}
```

### List Active Agents
* **URL**: `/api/agents`
* **Method**: `GET`
* **Response**:
```json
[
  {
    "id": "agt-101",
    "name": "Specter Analyst",
    "status": "Thinking"
  }
]
```

---

## 2. WebSocket Interface

### Endpoint
* **URL**: `ws://localhost:4000`

### Client Event: Command Execution
```json
{
  "type": "EXECUTE_COMMAND",
  "data": {
    "agentId": "agt-101",
    "command": "run-inference",
    "params": {
      "prompt": "Hello Kernel"
    }
  }
}
```

### Server Event: Telemetry Update
```json
{
  "type": "TELEMETRY",
  "data": {
    "cpu": 42.1,
    "memory": 1024,
    "timestamp": 1716503857
  }
}
```
