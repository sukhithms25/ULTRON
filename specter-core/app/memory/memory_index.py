from typing import Dict, List, Set
from app.memory.schemas import MemoryRecord

class MemoryIndex:
    """Indexes memory records dynamically by tags and identifiers."""

    def __init__(self):
        # Maps tag -> set of record_ids
        self._tag_index: Dict[str, Set[str]] = {}
        # Maps record_id -> MemoryRecord
        self._id_index: Dict[str, MemoryRecord] = {}

    def add(self, record: MemoryRecord) -> None:
        """Adds record to structural tag indices."""
        self._id_index[record.id] = record
        for tag in record.tags:
            if tag not in self._tag_index:
                self._tag_index[tag] = set()
            self._tag_index[tag].add(record.id)

    def remove(self, record_id: str) -> None:
        """Removes indices for a record."""
        record = self._id_index.pop(record_id, None)
        if record:
            for tag in record.tags:
                if tag in self._tag_index:
                    self._tag_index[tag].discard(record_id)
                    if not self._tag_index[tag]:
                        self._tag_index.pop(tag, None)

    def get_by_tag(self, tag: str) -> List[MemoryRecord]:
        """Looks up all indexed records containing the specified tag."""
        ids = self._tag_index.get(tag, set())
        return [self._id_index[rid] for rid in ids if rid in self._id_index]

    def clear(self) -> None:
        """Clears index records."""
        self._tag_index.clear()
        self._id_index.clear()
