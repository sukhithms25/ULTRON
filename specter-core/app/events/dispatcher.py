import heapq
import time
from typing import List, Tuple, Dict
from app.events.schemas import EventEnvelope, EventState, RetryPolicy, EventPriority
from app.events.event_handler import EventHandler
from app.events.subscriptions import Subscription
from app.events.dead_letter_queue import DeadLetterQueue

class EventDispatcher:
    """Invokes handlers for dispatched envelopes in strict priority order, handling retries."""

    def __init__(self, dlq: DeadLetterQueue):
        self.dlq = dlq
        # Queue elements are: (priority_value, insertion_index, envelope, subscription_list)
        self._queue: List[Tuple[int, int, EventEnvelope, List[Subscription]]] = []
        self._index = 0

    def enqueue(self, envelope: EventEnvelope, matched_subscriptions: List[Subscription]) -> None:
        """Pushes event envelope onto the priority min-heap queue."""
        envelope.state = EventState.QUEUED
        heapq.heappush(self._queue, (envelope.priority.value, self._index, envelope, matched_subscriptions))
        self._index += 1

    def dispatch_next(self) -> bool:
        """Pops the highest priority envelope and routes it to handlers, handling retries."""
        if not self._queue:
            return False
            
        priority_val, index, envelope, subs = heapq.heappop(self._queue)
        envelope.state = EventState.DISPATCHING
        
        for sub in subs:
            envelope.state = EventState.HANDLING
            success = self._dispatch_to_handler_with_retry(sub, envelope)
            if not success:
                envelope.state = EventState.FAILED
                return True
                
        envelope.state = EventState.COMPLETED
        return True

    def _dispatch_to_handler_with_retry(self, sub: Subscription, envelope: EventEnvelope) -> bool:
        """Runs the handler and applies retry cycles on error before failing to DLQ."""
        max_retries = 2
        retry_policy = envelope.retry_policy
        
        attempts = 0
        while attempts <= max_retries:
            try:
                sub.handler.handle(envelope)
                return True
            except Exception as err:
                attempts += 1
                if retry_policy == RetryPolicy.NONE or attempts > max_retries:
                    # Failed; route to Dead Letter Queue
                    self.dlq.push(envelope, f"Handler '{sub.subscription_id}' failed: {err}")
                    return False
                
                # Apply backoffs (low delays to keep unit tests fast)
                if retry_policy == RetryPolicy.FIXED:
                    time.sleep(0.001)
                elif retry_policy == RetryPolicy.EXPONENTIAL_BACKOFF:
                    time.sleep(0.001 * (2 ** attempts))
                elif retry_policy == RetryPolicy.MANUAL:
                    self.dlq.push(envelope, f"Manual policy halt: {err}")
                    return False
        return False
