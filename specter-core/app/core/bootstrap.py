import time
from typing import Tuple, Optional, List
from app.core.service_lifetime import ServiceLifetime
from app.core.container import Container
from app.core.module import Module
from app.core.configuration import SpecterConfig
from app.core.configuration_provider import ConfigurationProvider
from app.core.boot_report import BootReport, BootFailureReport
from app.core.exceptions import BootException

# Subsystem modules imports
from app.events.event_bus import EventBus
from app.events.subscriptions import SubscriptionRegistry
from app.events.dead_letter_queue import DeadLetterQueue
from app.events.dispatcher import EventDispatcher
from app.events.event_replay import EventReplayStore
from app.memory.memory_manager import MemoryManager
from app.perception.manager import PerceptionManager
from app.perception.sensor_registry import SensorRegistry
from app.perception.observation_bus import ObservationBus
from app.perception.aggregator import PerceptionAggregator
from app.perception.event_monitor import EventMonitor
from app.executive.executive_manager import ExecutiveManager
from app.executive.permission_engine import PermissionEngine
from app.executive.approval_engine import ApprovalEngine
from app.executive.tool_scheduler import ToolScheduler
from app.executive.executor import BaseExecutor
from app.executive.result_validator import ResultValidator
from app.executive.rollback_engine import RollbackEngine
from app.executive.audit_logger import AuditLogger
from app.tools.tool_registry import ToolRegistry
from app.tools.tool_executor import ToolExecutor
from app.runtime.service_registry import ServiceRegistry
from app.runtime.event_loop import EventLoop
from app.runtime.scheduler import RuntimeScheduler
from app.runtime.heartbeat import HeartbeatMonitor
from app.runtime.health_monitor import HealthMonitor
from app.runtime.orchestrator import RuntimeEventBus, RuntimeOrchestrator


class RuntimeModule(Module):
    """Installs Orchestration and runtime services."""
    def install(self, container: Container) -> None:
        container.register(RuntimeEventBus, RuntimeEventBus, ServiceLifetime.SINGLETON)
        container.register(ServiceRegistry, ServiceRegistry, ServiceLifetime.SINGLETON)
        container.register(EventLoop, EventLoop, ServiceLifetime.SINGLETON)
        container.register(RuntimeScheduler, RuntimeScheduler, ServiceLifetime.SINGLETON)
        container.register(HeartbeatMonitor, HeartbeatMonitor, ServiceLifetime.SINGLETON)
        container.register(HealthMonitor, HealthMonitor, ServiceLifetime.SINGLETON)
        container.register(RuntimeOrchestrator, RuntimeOrchestrator, ServiceLifetime.SINGLETON)


class EventsModule(Module):
    """Installs Unified Event System core bus."""
    def install(self, container: Container) -> None:
        container.register(SubscriptionRegistry, SubscriptionRegistry, ServiceLifetime.SINGLETON)
        container.register(DeadLetterQueue, DeadLetterQueue, ServiceLifetime.SINGLETON)
        container.register(EventDispatcher, EventDispatcher, ServiceLifetime.SINGLETON)
        container.register(EventReplayStore, EventReplayStore, ServiceLifetime.SINGLETON)
        container.register(EventBus, EventBus, ServiceLifetime.SINGLETON)


class PerceptionModule(Module):
    """Installs Sensory aggregation and sensors."""
    def install(self, container: Container) -> None:
        container.register(SensorRegistry, SensorRegistry, ServiceLifetime.SINGLETON)
        container.register(ObservationBus, ObservationBus, ServiceLifetime.SINGLETON)
        container.register(PerceptionAggregator, PerceptionAggregator, ServiceLifetime.SINGLETON)
        container.register(EventMonitor, EventMonitor, ServiceLifetime.SINGLETON)
        container.register(PerceptionManager, PerceptionManager, ServiceLifetime.SINGLETON)


class MemoryModule(Module):
    """Installs cognitive memory partitions."""
    def install(self, container: Container) -> None:
        container.register(MemoryManager, MemoryManager, ServiceLifetime.SINGLETON)


class ExecutiveModule(Module):
    """Installs safe execution engines."""
    def __init__(self, config: SpecterConfig):
        self.config = config

    def install(self, container: Container) -> None:
        # Pre-constructed workspace components
        perm = PermissionEngine(workspace_root=self.config.executive.workspace_root)
        audit = AuditLogger(logs_root=self.config.executive.workspace_root)
        
        container.register_instance(PermissionEngine, perm)
        container.register_instance(AuditLogger, audit)
        
        container.register(ApprovalEngine, ApprovalEngine, ServiceLifetime.SINGLETON)
        container.register(ToolScheduler, ToolScheduler, ServiceLifetime.SINGLETON)
        container.register(ResultValidator, ResultValidator, ServiceLifetime.SINGLETON)
        container.register(RollbackEngine, RollbackEngine, ServiceLifetime.SINGLETON)
        container.register(ToolRegistry, ToolRegistry, ServiceLifetime.SINGLETON)
        container.register(BaseExecutor, ToolExecutor, ServiceLifetime.SINGLETON)
        container.register(ExecutiveManager, ExecutiveManager, ServiceLifetime.SINGLETON)


def bootstrap(config_path: Optional[str] = None) -> Tuple[Container, BootReport]:
    """Runs composition root phases, validates dependencies, health checks, and freezes container."""
    phase_events = []
    start_time = time.perf_counter()
    container = Container()
    
    try:
        # Phase 1: Configuration
        phase_events.append("Configuration")
        provider = ConfigurationProvider(config_path)
        config = provider.load_config()
        
        # Phase 2: Registration
        phase_events.append("Registration")
        container.register_instance(SpecterConfig, config)
        container.install(RuntimeModule())
        container.install(EventsModule())
        container.install(PerceptionModule())
        container.install(MemoryModule())
        container.install(ExecutiveModule(config))

        # Phase 3: Validation
        phase_events.append("Validation")
        container.validate()

        # Phase 4: Construction
        phase_events.append("Construction")
        # Build core singleton objects
        bus = container.resolve(EventBus)
        orchestrator = container.resolve(RuntimeOrchestrator)
        memory = container.resolve(MemoryManager)
        perception = container.resolve(PerceptionManager)
        executive = container.resolve(ExecutiveManager)

        # Phase 5: Initialization
        phase_events.append("Initialization")
        memory.initialize()
        perception.initialize()

        # Phase 6: Health Verification
        phase_events.append("HealthVerification")
        if hasattr(memory, "health"):
            h_mem = memory.health()
            if h_mem.status != "RUNNING" and h_mem.status != "UNKNOWN":
                raise BootException("MemoryManager health verification failed on startup.")
        if hasattr(perception, "health"):
            h_per = perception.health()
            if h_per.status != "RUNNING" and h_per.status != "UNKNOWN":
                raise BootException("PerceptionManager health verification failed on startup.")

        # Freeze container
        container.freeze()
        
        duration = time.perf_counter() - start_time
        report = BootReport(
            services_registered=container.get_registered_types(),
            startup_time_seconds=duration,
            warnings=[],
            dependency_graph=container.build_dependency_graph(),
            configuration_source=config_path or "defaults",
            phase_events=phase_events
        )
        return container, report

    except Exception as e:
        duration = time.perf_counter() - start_time
        partial_report = BootReport(
            services_registered=container.get_registered_types() if 'container' in locals() else [],
            startup_time_seconds=duration,
            warnings=[],
            dependency_graph={},
            configuration_source=config_path or "defaults",
            phase_events=phase_events
        )
        fail_report = BootFailureReport(
            failed_phase=phase_events[-1] if phase_events else "Configuration",
            error_message=str(e),
            boot_report_so_far=partial_report
        )
        raise BootException(f"Boot sequence failed during phase '{fail_report.failed_phase}': {e}")
