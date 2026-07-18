import time
from typing import Optional, List, Dict
from app.runtime.lifecycle import RuntimeService
from app.runtime.schemas import ServiceDescriptor, ServiceHealth, HealthMetrics, ServiceState
from app.memory.schemas import (
    MemoryRecord, MemoryQuery, MemoryPolicy, MemorySnapshot, 
    MemoryType, MemoryEvent
)
from app.memory.exceptions import MemoryException, MemoryNotFoundException
from app.memory.working_memory import WorkingMemory
from app.memory.episodic_memory import EpisodicMemory
from app.memory.semantic_memory import SemanticMemory
from app.memory.execution_memory import ExecutionMemory
from app.memory.memory_index import MemoryIndex
from app.memory.retriever import Retriever
from app.memory.consolidator import Consolidator
from app.memory.memory_bus import MemoryBus
from app.telemetry.metrics import MetricsCollector

class MemoryManager(RuntimeService):
    """The unified cognitive memory controller for the Specter AI OS."""

    def __init__(self, descriptor: Optional[ServiceDescriptor] = None):
        if not descriptor:
            descriptor = ServiceDescriptor(
                service_id="memory",
                display_name="Memory Service",
                version="1.0.0",
                dependencies=[],
                capabilities=["memory.read", "memory.write"]
            )
        super().__init__(descriptor)
        self.bus = MemoryBus()
        self.stores = {
            MemoryType.WORKING: WorkingMemory(),
            MemoryType.EPISODIC: EpisodicMemory(),
            MemoryType.SEMANTIC: SemanticMemory(),
            MemoryType.EXECUTION: ExecutionMemory()
        }
        self.index = MemoryIndex()
        self.retriever = Retriever(self.stores)
        self.consolidator = Consolidator(self.stores, self.bus)
        self._metrics = MetricsCollector()

    def initialize(self) -> None:
        super().initialize()

    def start(self) -> None:
        super().start()
        self.transition_to(ServiceState.RUNNING)

    def pause(self) -> None:
        super().pause()

    def resume(self) -> None:
        super().resume()

    def stop(self) -> None:
        super().stop()
        self.transition_to(ServiceState.STOPPED)

    def shutdown(self) -> None:
        pass

    def health(self) -> ServiceHealth:
        # Aggregate simple counts
        total_records = sum(len(s._records) for s in self.stores.values())
        return ServiceHealth(
            status="RUNNING",
            latency=0.001,
            message="Memory service active and healthy.",
            metrics=HealthMetrics(memory_usage=total_records)
        )

    # --- Core Store & Retrieve Operations ---

    def store(self, record: MemoryRecord) -> None:
        """Persists a memory record in its declared store type and updates indices."""
        store = self.stores.get(record.memory_type)
        if not store:
            raise MemoryException(f"Invalid store destination type: '{record.memory_type}'")
        t0 = time.time()
        store.put(record)
        self.index.add(record)
        self.bus.publish_created(record.id, record.memory_type.value)
        self._metrics.increment("memory_writes_total", tags={"store": record.memory_type.value})
        self._metrics.record_timing("memory_latency_ms", (time.time() - t0) * 1000, tags={"op": "write"})

    def retrieve(self, query: MemoryQuery) -> List[MemoryRecord]:
        """Dispatches retrieval requests to the pipeline ranker."""
        t0 = time.time()
        results = self.retriever.retrieve(query)
        self._metrics.increment("memory_queries_total")
        self._metrics.record_timing("memory_latency_ms", (time.time() - t0) * 1000, tags={"op": "query"})
        return results

    def delete(self, record_id: str, mtype: MemoryType) -> None:
        """Removes a record from the active store and indices."""
        store = self.stores.get(mtype)
        if store:
            store.delete(record_id)
            self.index.remove(record_id)
            self.bus.publish_deleted(record_id)
            self._metrics.increment("memory_reads_total", tags={"op": "delete"})

    # --- Maintenance & Consolidation ---

    def consolidate(self, policy: MemoryPolicy) -> int:
        """Sweeps short-term working memory into long-term stores."""
        return self.consolidator.consolidate_working_memory(policy)

    def compact_all(self, policy: MemoryPolicy) -> None:
        """Prunes expired blocks across all storage partitions."""
        for store in self.stores.values():
            store.compact(policy)

    # --- Snapshots ---

    def take_snapshot(self, snapshot_id: str) -> MemorySnapshot:
        """Creates a snapshot of current working memory state."""
        working = self.stores[MemoryType.WORKING]
        assert isinstance(working, WorkingMemory)
        return working.create_snapshot(snapshot_id)

    def restore_snapshot(self, snapshot: MemorySnapshot) -> None:
        """Restores working memory from a snapshot."""
        working = self.stores[MemoryType.WORKING]
        assert isinstance(working, WorkingMemory)
        working.restore_snapshot(snapshot)
