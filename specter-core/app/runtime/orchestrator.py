import time
from typing import List, Callable, Dict, Any, Optional
from app.runtime.schemas import (
    RuntimePhase, RuntimeEvent, RuntimeEventType, ServiceState, 
    RecoveryPolicy, ServiceDescriptor, ServiceHealth
)
from app.runtime.exceptions import RuntimeException, LifecycleException
from app.runtime.service_registry import ServiceRegistry
from app.runtime.dependency_graph import DependencyGraph, TopologicalResolver
from app.runtime.startup import StartupPlan, StartupRunner
from app.runtime.shutdown import ShutdownPlan, ShutdownRunner
from app.runtime.event_loop import EventLoop
from app.runtime.scheduler import RuntimeScheduler
from app.runtime.heartbeat import HeartbeatMonitor
from app.runtime.health_monitor import HealthMonitor
from app.runtime.lifecycle import RuntimeService
from app.telemetry.logger import Logger
from app.telemetry.schemas import LogLevel

class RuntimeEventBus:
    """Manages publishing and subscribing to runtime-level notifications."""

    def __init__(self):
        self._listeners: List[Callable[[RuntimeEvent], None]] = []

    def subscribe(self, callback: Callable[[RuntimeEvent], None]) -> None:
        """Registers an event subscription callback."""
        self._listeners.append(callback)

    def publish(self, event: RuntimeEvent) -> None:
        """Publishes event to all active subscribers."""
        for callback in self._listeners:
            try:
                callback(event)
            except Exception:
                pass


class RuntimeOrchestrator:
    """The central nervous system coordinating startup, recovery, and service loops."""

    def __init__(
        self,
        registry: ServiceRegistry,
        event_bus: Optional[RuntimeEventBus] = None,
        event_loop: Optional[EventLoop] = None,
        scheduler: Optional[RuntimeScheduler] = None,
        heartbeat: Optional[HeartbeatMonitor] = None,
        health: Optional[HealthMonitor] = None,
        logger: Optional[Logger] = None
    ):
        self.registry = registry
        self.bus = event_bus or RuntimeEventBus()
        self.loop = event_loop or EventLoop()
        self.scheduler = scheduler or RuntimeScheduler()
        self.heartbeat = heartbeat or HeartbeatMonitor(registry)
        self.health = health or HealthMonitor(registry)
        self._log = logger or Logger(subsystem="runtime", min_level=LogLevel.DEBUG)
        
        self.phase = RuntimePhase.BOOTSTRAPPING
        self.startup_plan: Optional[StartupPlan] = None
        self.shutdown_plan: Optional[ShutdownPlan] = None

    def _emit_event(self, etype: RuntimeEventType, service_id: str, payload: dict) -> None:
        """Helper to package and publish a runtime event."""
        event = RuntimeEvent(
            event_type=etype,
            timestamp=time.time(),
            service_id=service_id,
            payload=payload
        )
        self.bus.publish(event)

    def bootstrap(self) -> None:
        """Transitions to BOOTSTRAPPING phase."""
        self.phase = RuntimePhase.BOOTSTRAPPING
        self._log.info("Runtime bootstrapping started", phase=self.phase.value)
        self._emit_event(RuntimeEventType.SERVICE_STARTED, "runtime", {"phase": self.phase.value})

    def initialize_services(self) -> None:
        """Builds static dependency graph and initializes startup plans topological order."""
        self.phase = RuntimePhase.INITIALIZING
        
        descriptors = self.registry.list_descriptors()
        graph = DependencyGraph(descriptors)
        order = TopologicalResolver.resolve(graph)
        
        self.startup_plan = StartupPlan(order)
        self.shutdown_plan = ShutdownPlan(list(reversed(order)))

        # Initialize sequence
        for sid in self.startup_plan.service_ids:
            service = self.registry.get_service(sid)
            if service:
                try:
                    service.initialize()
                    self._log.info("Service initialized", service_id=sid)
                    self._emit_event(RuntimeEventType.SERVICE_STARTED, sid, {"status": "INITIALIZED"})
                except Exception as e:
                    service.transition_to(ServiceState.FAILED)
                    self._log.error("Service initialization failed", service_id=sid, error=str(e))
                    self._emit_event(RuntimeEventType.SERVICE_FAILED, sid, {"error": str(e)})
                    raise LifecycleException(f"Failed to initialize service '{sid}': {e}")

        self._log.info("Runtime READY — all services initialized")
        self.phase = RuntimePhase.READY

    def start(self) -> None:
        """Starts all services in topological order and kicks off loop."""
        if self.phase != RuntimePhase.READY:
            self.initialize_services()
            
        self.phase = RuntimePhase.RUNNING
        for sid in self.startup_plan.service_ids:
            service = self.registry.get_service(sid)
            if service:
                try:
                    service.start()
                    service.transition_to(ServiceState.RUNNING)
                    self._emit_event(RuntimeEventType.SERVICE_STARTED, sid, {"status": "RUNNING"})
                except Exception as e:
                    service.transition_to(ServiceState.FAILED)
                    self._emit_event(RuntimeEventType.SERVICE_FAILED, sid, {"error": str(e)})
                    self.phase = RuntimePhase.DEGRADED
                    self._handle_recovery(service)
                    raise LifecycleException(f"Failed to start service '{sid}': {e}")
                    
        self.loop.start()

    def stop(self) -> None:
        """Stops and cleans up services in reverse topological order."""
        self._log.info("Runtime shutdown initiated")
        self.phase = RuntimePhase.SHUTTING_DOWN
        self.loop.stop()
        
        if self.shutdown_plan:
            for sid in self.shutdown_plan.service_ids:
                service = self.registry.get_service(sid)
                if service:
                    try:
                        service.stop()
                        service.transition_to(ServiceState.STOPPED)
                        service.shutdown()
                        self._log.info("Service stopped", service_id=sid)
                        self._emit_event(RuntimeEventType.SERVICE_STOPPED, sid, {"status": "STOPPED"})
                    except Exception as e:
                        service.transition_to(ServiceState.FAILED)
                        self._log.error("Service stop failed", service_id=sid, error=str(e))
                        self._emit_event(RuntimeEventType.SERVICE_FAILED, sid, {"error": str(e)})
                        
        self._log.info("Runtime STOPPED")
        self.phase = RuntimePhase.STOPPED

    def _handle_recovery(self, service: RuntimeService) -> None:
        """Triggers recovery protocols on failed services."""
        policy = service.descriptor().recovery_policy
        if policy == RecoveryPolicy.NEVER:
            return

        if policy == RecoveryPolicy.IMMEDIATE:
            try:
                # Transition failed -> recovering -> initializing
                service.transition_to(ServiceState.RECOVERING)
                service.transition_to(ServiceState.INITIALIZING)
                service.initialize()
                service.transition_to(ServiceState.STARTING)
                service.start()
                service.transition_to(ServiceState.RUNNING)
                self._emit_event(
                    RuntimeEventType.SERVICE_STARTED, 
                    service.descriptor().service_id, 
                    {"recovered": True}
                )
            except Exception as err:
                service.transition_to(ServiceState.FAILED)
                self._emit_event(
                    RuntimeEventType.SERVICE_FAILED, 
                    service.descriptor().service_id, 
                    {"recovery_error": str(err)}
                )
