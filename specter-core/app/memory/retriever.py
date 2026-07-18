from typing import List, Dict
from app.memory.memory_store import MemoryStore
from app.memory.memory_ranker import MemoryRanker
from app.memory.schemas import MemoryRecord, MemoryQuery, MemoryType

class Retriever:
    """Dispatches search queries to appropriate MemoryStores and ranks results."""

    def __init__(self, stores: Dict[MemoryType, MemoryStore]):
        self.stores = stores

    def retrieve(self, query: MemoryQuery) -> List[MemoryRecord]:
        """Runs candidate retrieval from matching stores, ranks, and returns ordered results."""
        candidates = []
        
        # Determine target stores
        target_types = query.memory_types if query.memory_types else list(MemoryType)
        
        # 1. Execute metadata and keyword searches
        for mtype in target_types:
            store = self.stores.get(mtype)
            if store:
                candidates.extend(store.query(query))

        # 2. Run ranking pipeline
        ranked = MemoryRanker.rank(candidates)
        return ranked[:query.limit]

    def retrieve_vector(self, query: MemoryQuery) -> List[MemoryRecord]:
        """Placeholder interface preparing for future semantic embedding models."""
        raise NotImplementedError("Vector embeddings retrieval is not implemented yet.")
