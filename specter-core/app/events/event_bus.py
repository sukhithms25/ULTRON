from typing import List, Optional
from app.events.schemas import EventEnvelope, DeliveryPolicy, EventState
from app.events.subscriptions import SubscriptionRegistry, Subscription
from app.events.filters import SubscriptionFilter
from app.events.middleware import EventMiddleware
from app.events.dispatcher import EventDispatcher
from app.events.dead_letter_queue import DeadLetterQueue
from app.events.event_replay import EventReplayStore
from app.events.exceptions import EventException
from app.events.event_handler import EventHandler
from app.telemetry.metrics import MetricsCollector

class EventBus:
    """The central unified communication backbone of the Specter platform."""

    def __init__(
        self,
        registry: Optional[SubscriptionRegistry] = None,
        middlewares: Optional[List[EventMiddleware]] = None,
        dispatcher: Optional[EventDispatcher] = None,
        dlq: Optional[DeadLetterQueue] = None,
        replay_store: Optional[EventReplayStore] = None,
        metrics: Optional[MetricsCollector] = None
    ):
        self.registry = registry or SubscriptionRegistry()
        self.middlewares = middlewares or []
        self.dlq = dlq or DeadLetterQueue()
        self.dispatcher = dispatcher or EventDispatcher(self.dlq)
        self.replay_store = replay_store or EventReplayStore()
        self._metrics = metrics or MetricsCollector()

    def subscribe(self, subscription_id: str, handler: EventHandler, filter_pattern: SubscriptionFilter) -> None:
        """Registers a subscription handler."""
        sub = Subscription(subscription_id, handler, filter_pattern)
        self.registry.register(sub)

    def unsubscribe(self, subscription_id: str) -> None:
        """Unregisters subscription by ID."""
        self.registry.unregister(subscription_id)

    def publish(self, envelope: EventEnvelope) -> None:
        """Publishes event envelope through middleware, replays, and dispatches."""
        self._metrics.increment("events_published_total", tags={"event_type": envelope.event.event_type})

        # 1. Check Delivery Policy
        policy = envelope.delivery_policy
        if policy in [DeliveryPolicy.AT_LEAST_ONCE, DeliveryPolicy.EXACTLY_ONCE]:
            raise NotImplementedError(f"Delivery policy '{policy.value}' is defined but not supported yet.")

        # 2. Run Middleware Pipeline
        for middleware in self.middlewares:
            try:
                middleware.process(envelope)
            except Exception as err:
                # Fatal validation or metric errors route to DLQ
                self._metrics.increment("dispatch_failures_total", tags={"reason": "middleware"})
                self.dlq.push(envelope, f"Middleware pipeline failure: {err}")
                raise EventException(f"Event rejected by middleware pipeline: {err}")

        # 3. Cache in Replay history
        self.replay_store.record(envelope)

        # 4. Resolve matched subscriptions
        matched = []
        for sub in self.registry.list_subscriptions():
            if sub.filter_pattern.matches(envelope) and sub.handler.handles(envelope.event.event_type):
                matched.append(sub)

        if not matched:
            # Best effort or fire-and-forget allows zero subscribers
            envelope.state = EventState.COMPLETED
            return

        # 5. Enqueue in transport/dispatcher and dispatch
        self.dispatcher.enqueue(envelope, matched)
        self.dispatcher.dispatch_next()
        self._metrics.increment("events_processed_total", tags={"event_type": envelope.event.event_type})

    def publish_async(self, envelope: EventEnvelope) -> None:
        """Asynchronous execution interface stub."""
        raise NotImplementedError("Asynchronous events transport is not supported yet.")
