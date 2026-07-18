from typing import Dict, Any, List
from app.cognitive.intent_engine import IntentEngine
from app.cognitive.goal_manager import GoalManager
from app.cognitive.planner import CognitivePlanner
from app.cognitive.context_builder import ContextBuilder
from app.cognitive.prompt_composer import PromptComposer
from app.cognitive.model_router import ModelRouter
from app.cognitive.reflection_engine import ReflectionEngine
from app.cognitive.providers.base import BaseProvider
from app.cognitive.schemas import ReasoningRequest, ReasoningResponse, TokenUsage

class ReasoningEngine:
    """
    Coordinates the 8-stage cognitive reasoning pipeline:
    Intent ➔ Goal Manager ➔ Planner ➔ Context Builder ➔ Prompt Composer ➔ Model Router ➔ Provider ➔ Reflection Engine
    """

    def __init__(
        self,
        intent_engine: IntentEngine,
        goal_manager: GoalManager,
        planner: CognitivePlanner,
        context_builder: ContextBuilder,
        prompt_composer: PromptComposer,
        model_router: ModelRouter,
        reflection_engine: ReflectionEngine
    ):
        self.intent_engine = intent_engine
        self.goal_manager = goal_manager
        self.planner = planner
        self.context_builder = context_builder
        self.prompt_composer = prompt_composer
        self.model_router = model_router
        self.reflection_engine = reflection_engine

    def execute_pipeline(
        self,
        prompt_str: str,
        provider: BaseProvider,
        raw_context_data: Dict[str, Any],
        system_prompt_template: str,
        constraints: List[str]
    ) -> Dict[str, Any]:
        """Runs the cognitive pipeline step-by-step."""
        # 1. Intent Classification
        intent = self.intent_engine.classify(prompt_str)

        # 2. Goal Formulation
        goal = self.goal_manager.create_goal(
            goal_id="g-101", 
            description=prompt_str, 
            complexity="medium" if "complex" in prompt_str.lower() else "low"
        )

        # 3. Strategy Planning
        model_name = provider.metadata().name
        plan = self.planner.formulate_plan(goal_id=goal["id"], goal=goal, target_model=model_name)

        # 4. Context Assembly
        # Inject standard elements if missing from raw data
        for k in ["goal", "task", "memory", "conversation", "events", "plugins", "tools", "environment"]:
            if k not in raw_context_data:
                raw_context_data[k] = {}
        context = self.context_builder.build(raw_context_data)

        # 5. Prompt Composition
        composed_prompt = self.prompt_composer.compose(
            context=context,
            system_prompt_template=system_prompt_template,
            constraints=constraints
        )

        # 6. Model Routing
        category = self.model_router.determine_category(
            ReasoningRequest(system_prompt=composed_prompt.system_prompt, messages=[])
        )
        routed_model = self.model_router.route(category)

        # 7. Model Execution
        # We package the compiled prompts into the request
        request = ReasoningRequest(
            system_prompt=composed_prompt.system_prompt,
            messages=[{"role": "user", "content": composed_prompt.user_prompt}],
            router_choices={"category": category, "model": routed_model}
        )
        
        # Invoke provider generate method (this will throw NotImplementedError in default mocks,
        # but can be verified through tests using mock providers)
        response = provider.generate(request)

        # 8. Reflection Assessment
        reflection = self.reflection_engine.reflect(response)

        return {
            "intent": intent,
            "goal": goal,
            "plan": plan,
            "context": context,
            "prompt": composed_prompt,
            "routed_model": routed_model,
            "response": response,
            "reflection": reflection
        }
