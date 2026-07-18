from app.utils.logging import get_logger
from app.di.container import container
from app.plugins.loader import PluginLoader
from app.pipeline.manager import CommandPipeline
from app.pipeline.stages import (
    CommandParser, CommandValidator, CommandPlanner,
    CommandPermissionCheck, CommandToolSelection,
    CommandExecution, CommandMemory, CommandResponse
)
from app.permissions.policies import PermissionPolicies
from app.core import Agent, AgentState, AgentManager, Blackboard, HostResourceManager, Telemetry
from app.tasks import Goal, Task, TaskStatus, TaskGraph, DependencyScheduler
from app.memory.working import WorkingMemory
from app.execution.recovery import SimpleRecoveryEngine
import time

logger = get_logger("app.main")

class WebDeveloperAgent(Agent):
    """
    Concrete mock agent for validation.
    """
    def initialize(self) -> None:
        logger.info(f"[{self.name}] Initializing runtime resources.")
    def run(self) -> None:
        logger.info(f"[{self.name}] Executing task loop.")
    def pause(self) -> None:
        logger.info(f"[{self.name}] Pausing active tasks.")
    def resume(self) -> None:
        logger.info(f"[{self.name}] Resuming tasks.")
    def stop(self) -> None:
        logger.info(f"[{self.name}] Stopping loop.")
    def shutdown(self) -> None:
        logger.info(f"[{self.name}] Releasing files and connections.")

def main():
    logger.info("==================================================")
    logger.info("Bootstrapping Specter Agent Platform (Sprint 3)")
    logger.info("==================================================")

    # 1. Setup DI Container Registrations (Task 1)
    container.register(PermissionPolicies, lambda: PermissionPolicies())
    container.register(PluginLoader, lambda: PluginLoader())
    container.register(CommandPipeline, lambda: CommandPipeline())
    container.register(AgentManager, lambda: AgentManager())
    container.register(Blackboard, lambda: Blackboard())
    container.register(HostResourceManager, lambda: HostResourceManager())
    container.register(Telemetry, lambda: Telemetry())
    container.register(DependencyScheduler, lambda: DependencyScheduler())
    container.register(SimpleRecoveryEngine, lambda: SimpleRecoveryEngine())

    # Resolve core systems
    policies = container.resolve(PermissionPolicies)
    loader = container.resolve(PluginLoader)
    pipeline = container.resolve(CommandPipeline)
    agent_manager = container.resolve(AgentManager)
    blackboard = container.resolve(Blackboard)
    resource_manager = container.resolve(HostResourceManager)
    telemetry = container.resolve(Telemetry)
    scheduler = container.resolve(DependencyScheduler)
    recovery_engine = container.resolve(SimpleRecoveryEngine)

    # Load permission scopes
    policies.load_policies()

    # Discover and initialize plugin modules
    loader.discover_and_load()

    # 2. Spawning Agents and State Transitions (Task 2 & 3)
    dev_agent = WebDeveloperAgent("agent-001", "WebCoder")
    agent_manager.spawn_agent(dev_agent)
    dev_agent.transition_to(AgentState.RUNNING)
    
    # Setup working memory (Task 8)
    working_memory = WorkingMemory(dev_agent.id)

    # 3. Formulating Goals and Task Graph DAGs (Task 4, 5 & 6)
    goal = Goal("goal-101", "Build portfolio website")
    working_memory.current_goal = goal
    
    dag = TaskGraph(goal.id)
    
    # Define tasks with dependencies
    t_design = Task("task-1", goal.id, "Design website layout", "VSCodeTool", priority=3)
    t_code = Task("task-2", goal.id, "Develop frontend components", "VSCodeTool", priority=2, dependencies=["task-1"])
    t_test = Task("task-3", goal.id, "Execute validation checks", "TerminalTool", priority=1, dependencies=["task-2"], arguments={"fallback_tool": "FileTool"})
    
    dag.add_task(t_design)
    dag.add_task(t_code)
    dag.add_task(t_test)

    # 4. Scheduling Tasks (Task 7)
    execution_list = scheduler.schedule(dag)

    # 5. Resource Tracking & Telemetry (Task 11 & 12)
    resource_manager.allocate_resource("CPU", 15.0)
    resource_manager.allocate_resource("RAM", 2.0)
    logger.info(f"Allocated resource load. Current footprint: {resource_manager.get_utilization().get('allocated')}")

    # 6. Blackboard Communications (Task 9)
    blackboard.post("layout_status", "Design wireframes finalized.", dev_agent.name)

    # 7. Step Loop & Recovery Simulation (Task 10)
    for task in execution_list:
        working_memory.set_task(task)
        task.status = TaskStatus.RUNNING
        logger.info(f"Executing scheduled task: '{task.name}' using tool '{task.tool}'")
        
        # Simulate execution failure on task-3 (Test execution failure)
        if task.id == "task-3":
            logger.warning(f"Simulating tool execution failure for task: '{task.name}'")
            telemetry.record_failure()
            
            # Audit recovery courses of action
            action = recovery_engine.handle_failure(task, {"error": "Subprocess crash"})
            if action == "alternate_tool":
                logger.info(f"Rerunning task using alternate tool: '{task.tool}'")
                telemetry.record_retry()
                telemetry.record_tool_usage(task.tool)
                task.status = TaskStatus.COMPLETED
            else:
                task.status = TaskStatus.FAILED
        else:
            telemetry.record_tool_usage(task.tool)
            telemetry.record_task_completion()
            task.status = TaskStatus.COMPLETED

    # Compile telemetry metrics
    metrics = telemetry.finalize_metrics()
    logger.info(f"Execution complete. Summary of metrics: {metrics}")

    # Cleanup resource footprints
    resource_manager.release_resource("CPU", 15.0)
    resource_manager.release_resource("RAM", 2.0)
    agent_manager.destroy_agent(dev_agent.id)
    
    logger.info("==================================================")

if __name__ == "__main__":
    main()
