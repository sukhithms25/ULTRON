import time
from typing import Optional, List, Dict
from app.memory.memory_store import MemoryStore
from app.memory.schemas import MemoryRecord, MemoryQuery, MemoryPolicy, MemorySnapshot, MemoryType

class WorkingMemory(MemoryStore):
    """Session-scoped volatile memory storage partition supporting snapshots."""

    def __init__(self):
        self._records: Dict[str, MemoryRecord] = {}

    def put(self, record: MemoryRecord) -> None:
        record.memory_type = MemoryType.WORKING
        self._records[record.id] = record

    def get(self, record_id: str) -> Optional[MemoryRecord]:
        return self._records.get(record_id)

    def delete(self, record_id: str) -> None:
        self._records.pop(record_id, None)

    def query(self, query: MemoryQuery) -> List[MemoryRecord]:
        results = []
        for r in self._records.values():
            if query.tags and not all(t in r.tags for t in query.tags):
                continue
            if r.importance < query.min_importance:
                continue
            if r.confidence < query.min_confidence:
                continue
            if query.keywords:
                payload_str = str(r.payload).lower()
                if not any(k.lower() in payload_str for k in query.keywords):
                    continue
            results.append(r)
        return results[:query.limit]

    def compact(self, policy: MemoryPolicy) -> None:
        # Working memory compaction removes records older than retention or below threshold
        now = time.time()
        to_delete = []
        for rid, r in self._records.items():
            age_days = (now - r.timestamp) / 86400.0
            if age_days > policy.retention_days or r.importance < policy.importance_threshold:
                to_delete.append(rid)
        for rid in to_delete:
            self.delete(rid)

    def create_snapshot(self, snapshot_id: str) -> MemorySnapshot:
        """Saves a point-in-time state of all working memories."""
        copied_records = [r.model_copy(deep=True) for r in self._records.values()]
        return MemorySnapshot(
            snapshot_id=snapshot_id,
            timestamp=time.time(),
            records=copied_records
        )

    def restore_snapshot(self, snapshot: MemorySnapshot) -> None:
        """Restores working memories from a snapshot."""
        self._records.clear()
        for r in snapshot.records:
            self._records[r.id] = r.model_copy(deep=True)
