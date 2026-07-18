import time
import pytest
from app.memory.retriever import Retriever
from app.memory.working_memory import WorkingMemory
from app.memory.episodic_memory import EpisodicMemory
from app.memory.schemas import MemoryRecord, MemoryQuery, MemoryProvenance, MemoryType

def test_retriever_cross_store_query():
    working = WorkingMemory()
    episodic = EpisodicMemory()
    
    stores = {
        MemoryType.WORKING: working,
        MemoryType.EPISODIC: episodic
    }
    
    retriever = Retriever(stores)
    
    # Put records in both
    r1 = MemoryRecord(id="r1", timestamp=time.time() - 10, source=MemoryProvenance.user, tags=["test", "tag1"], confidence=0.8, importance=0.5, payload={"text": "hello word"})
    r2 = MemoryRecord(id="r2", timestamp=time.time(), source=MemoryProvenance.cognitive, tags=["test", "tag2"], confidence=0.9, importance=0.9, payload={"text": "another entry"})
    
    working.put(r1)
    episodic.put(r2)
    
    # 1. Query by tag
    q_tag = MemoryQuery(tags=["test"], limit=5)
    res_tag = retriever.retrieve(q_tag)
    assert len(res_tag) == 2
    
    # Highest ranked first (r2 has higher confidence & importance & timestamp)
    assert res_tag[0].id == "r2"
    assert res_tag[1].id == "r1"
    
    # 2. Query by keyword
    q_key = MemoryQuery(keywords=["word"], limit=5)
    res_key = retriever.retrieve(q_key)
    assert len(res_key) == 1
    assert res_key[0].id == "r1"

def test_retriever_vector_stubs():
    retriever = Retriever({})
    with pytest.raises(NotImplementedError):
        retriever.retrieve_vector(MemoryQuery())
