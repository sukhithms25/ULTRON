import time
from typing import Dict, List
from app.memory.memory_store import MemoryStore
from app.memory.schemas import MemoryRecord, MemoryPolicy, MemoryType, MemoryProvenance
from app.memory.exceptions import ConsolidationException
from app.memory.memory_bus import MemoryBus

class Consolidator:
    """Consolidates working memory items to permanent long-term memory stores."""

    def __init__(self, stores: Dict[MemoryType, MemoryStore], bus: MemoryBus):
        self.stores = stores
        self.bus = bus

    def consolidate_working_memory(self, policy: MemoryPolicy) -> int:
        """
        Scans WORKING store. Translocates items exceeding importance thresholds
        into EPISODIC, SEMANTIC, or EXECUTION stores. Returns count of moved items.
        """
        working = self.stores.get(MemoryType.WORKING)
        if not working:
            raise ConsolidationException("Working memory store missing from registry.")

        # Query all working memory candidates
        from app.memory.schemas import MemoryQuery
        query = MemoryQuery(limit=1000)
        candidates = working.query(query)
        
        consolidated_count = 0
        for record in candidates:
            if record.importance >= policy.importance_threshold:
                # Decide target store type based on tags and provenance
                target_type = self._resolve_target_type(record)
                target_store = self.stores.get(target_type)
                
                if target_store:
                    # Copy to long term store
                    long_term_rec = record.model_copy(deep=True)
                    long_term_rec.memory_type = target_type
                    target_store.put(long_term_rec)
                    
                    # Delete from working
                    working.delete(record.id)
                    consolidated_count += 1
                    
                    # Emit consolidation event
                    self.bus.publish_consolidated(record.id, target_type)

        return consolidated_count

    def _resolve_target_type(self, record: MemoryRecord) -> MemoryType:
        """Determines destination store based on record traits."""
        tags = [t.lower() for t in record.tags]
        if "fact" in tags or "concept" in tags or "rule" in tags:
            return MemoryType.SEMANTIC
        if record.source in [MemoryProvenance.tool, MemoryProvenance.executive]:
            return MemoryType.EXECUTION
        if "episode" in tags or record.source == MemoryProvenance.user:
            return MemoryType.EPISODIC
        # Default fallback
        return MemoryType.EPISODIC
