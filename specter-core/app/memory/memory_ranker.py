import time
from typing import List
from app.memory.schemas import MemoryRecord

class MemoryRanker:
    """Scores and orders candidate memory records by multiple criteria."""

    @staticmethod
    def rank(
        candidates: List[MemoryRecord],
        w_confidence: float = 0.25,
        w_importance: float = 0.45,
        w_freshness: float = 0.30
    ) -> List[MemoryRecord]:
        """
        Sorts candidates by a weighted score of:
        - Confidence level (0.0 to 1.0)
        - Importance level (0.0 to 1.0)
        - Freshness/recency (inverse time delta)
        """
        if not candidates:
            return []

        now = time.time()
        
        # Calculate freshness bounds to normalize freshness scores
        timestamps = [r.timestamp for r in candidates]
        min_ts = min(timestamps)
        max_ts = max(timestamps)
        ts_range = max_ts - min_ts if max_ts > min_ts else 1.0

        def score_record(record: MemoryRecord) -> float:
            # Freshness score normalized: 1.0 = newest, 0.0 = oldest in candidates
            freshness = (record.timestamp - min_ts) / ts_range
            
            score = (
                (record.confidence * w_confidence) +
                (record.importance * w_importance) +
                (freshness * w_freshness)
            )
            return score

        # Rank descending
        return sorted(candidates, key=score_record, reverse=True)
