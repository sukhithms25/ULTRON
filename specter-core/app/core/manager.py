from typing import Dict, List
from .agent import Agent, AgentState
from app.utils.logging import get_logger

logger = get_logger("app.core.manager")

class AgentManager:
    """
    Manages active agent instances, heartbeats, and health queries.
    """
    def __init__(self):
        self._agents: Dict[str, Agent] = {}

    def spawn_agent(self, agent: Agent) -> None:
        if agent.id in self._agents:
            raise ValueError(f"Agent with ID '{agent.id}' is already spawned.")
        self._agents[agent.id] = agent
        agent.initialize()
        agent.transition_to(AgentState.READY)
        logger.info(f"Spawned agent: '{agent.name}' (ID: {agent.id})")

    def destroy_agent(self, agent_id: str) -> None:
        if agent_id not in self._agents:
            raise KeyError(f"Agent ID '{agent_id}' is not active.")
        agent = self._agents[agent_id]
        agent.stop()
        agent.shutdown()
        agent.transition_to(AgentState.SHUTDOWN)
        del self._agents[agent_id]
        logger.info(f"Destroyed agent: '{agent.name}'")

    def pause_agent(self, agent_id: str) -> None:
        agent = self._agents[agent_id]
        agent.pause()
        agent.transition_to(AgentState.WAITING)

    def resume_agent(self, agent_id: str) -> None:
        agent = self._agents[agent_id]
        agent.resume()
        agent.transition_to(AgentState.RUNNING)

    def check_health(self) -> Dict[str, str]:
        """
        Queries states across all active agents.
        """
        logger.info("Executing heartbeat check across agents...")
        health = {}
        for aid, agent in self._agents.items():
            health[aid] = agent.state.value
            logger.info(f"  Agent {agent.name} ({aid}) - state: {agent.state.value}")
        return health

    def list_agents(self) -> List[Agent]:
        return list(self._agents.values())
