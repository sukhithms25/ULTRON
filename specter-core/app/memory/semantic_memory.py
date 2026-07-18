import time
from typing import Optional, List, Dict
from app.memory.memory_store import MemoryStore
from app.memory.schemas import MemoryRecord, MemoryQuery, MemoryPolicy, MemoryType

class SemanticMemory(MemoryStore):
    """Concept-scoped and rule-scoped persistent memory store."""

    def __init__(self):
        self._records: Dict[str, MemoryRecord] = {}

    def put(self, record: MemoryRecord) -> None:
        record.memory_type = MemoryType.SEMANTIC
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
        # Semantic memories are highly permanent, only delete if expire flag is explicit
        if not policy.expiration:
            return
        now = time.time()
        to_delete = []
        for rid, r in self._records.items():
            age_days = (now - r.timestamp) / 86400.0
            if age_days > policy.retention_days:
                to_delete.append(rid)
        for rid in to_delete:
            self.delete(rid)
