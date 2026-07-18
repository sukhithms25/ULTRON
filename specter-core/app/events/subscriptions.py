from typing import Dict, List
from app.events.event_handler import EventHandler
from app.events.filters import SubscriptionFilter
from app.events.exceptions import SubscriptionException

class Subscription:
    """Combines filter patterns and target handlers."""

    def __init__(self, subscription_id: str, handler: EventHandler, filter_pattern: SubscriptionFilter):
        self.subscription_id = subscription_id
        self.handler = handler
        self.filter_pattern = filter_pattern


class SubscriptionRegistry:
    """Manages active subscriptions and detects duplicates."""

    def __init__(self):
        self._subscriptions: Dict[str, Subscription] = {}

    def register(self, sub: Subscription) -> None:
        """Saves subscription, raising an exception if the ID is duplicated."""
        if sub.subscription_id in self._subscriptions:
            raise SubscriptionException(
                f"Duplicate subscription ID registration attempt: '{sub.subscription_id}'"
            )
        # Handler check
        for registered in self._subscriptions.values():
            if registered.handler == sub.handler and registered.filter_pattern == sub.filter_pattern:
                raise SubscriptionException("Identical handler and filter already registered.")
        self._subscriptions[sub.subscription_id] = sub

    def unregister(self, subscription_id: str) -> None:
        """Removes a subscription registry entry."""
        self._subscriptions.pop(subscription_id, None)

    def list_subscriptions(self) -> List[Subscription]:
        """Lists all subscriptions."""
        return list(self._subscriptions.values())
