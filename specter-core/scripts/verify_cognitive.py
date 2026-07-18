import os
import sys

# Ensure specter-core root is in system path for local imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.cognitive.intent_engine import IntentEngine
from app.cognitive.goal_manager import GoalManager
from app.cognitive.planner import CognitivePlanner
from app.cognitive.context_builder import ContextBuilder
from app.cognitive.prompt_composer import PromptComposer
from app.cognitive.model_router import ModelRouter
from app.cognitive.reflection_engine import ReflectionEngine
from app.cognitive.providers.ollama import OllamaProvider
from app.cognitive.reasoning_engine import ReasoningEngine
from app.cognitive.schemas import Message, Conversation

def main():
    print("==================================================")
    print("Running Specter End-to-End Cognitive Core Verification")
    print("==================================================")

    # Initialize engines
    intent_eng = IntentEngine()
    goal_mgr = GoalManager()
    planner = CognitivePlanner()
    ctx_builder = ContextBuilder()
    composer = PromptComposer()
    router = ModelRouter()
    reflection_eng = ReflectionEngine()
    
    # Initialize Ollama Provider
    # Using 'qwen2.5-coder:7b' or 'llama3:latest' if available, otherwise fallback
    provider = OllamaProvider(model_name="qwen2.5-coder:7b")
    provider.initialize()
    
    # Check if the chosen model is available, fallback to llama3:latest if not
    try:
        available = provider.discover_models()
        if "qwen2.5-coder:7b" not in available:
            print("[Info] 'qwen2.5-coder:7b' not discovered, searching alternatives...")
            alternatives = [m for m in available if "llama" in m or "qwen" in m or "coder" in m]
            if alternatives:
                provider.model_name = alternatives[0]
                print(f"[Info] Switched model to: {provider.model_name}")
            else:
                provider.model_name = "llama3:latest"
        
        # Re-initialize to cache correct metadata
        provider.initialize()
    except Exception as e:
        print(f"[Warning] Could not list models: {e}. Defaulting to llama3:latest.")
        provider.model_name = "llama3:latest"
        provider.initialize()

    # Formulate Reasoning Pipeline
    engine = ReasoningEngine(
        intent_engine=intent_eng,
        goal_manager=goal_mgr,
        planner=planner,
        context_builder=ctx_builder,
        prompt_composer=composer,
        model_router=router,
        reflection_engine=reflection_eng
    )

    # Test parameters
    goal_desc = "Build a REST API in Python using FastAPI with standard endpoints."
    raw_context = {
        "goal": {"description": goal_desc},
        "task": {"description": "Write API controller code"},
        "memory": {"working": "Need to follow REST conventions."},
        "conversation": {
            "messages": [
                {"role": "user", "content": "Can you design a quick endpoint?"}
            ]
        },
        "events": {"recent": "Session started"},
        "plugins": {"loaded": ["Terminal", "Filesystem"]},
        "tools": {"available": ["Terminal", "Filesystem"]},
        "environment": {"os": "windows"}
    }

    print("\n[Pipeline Triggered] executing stages...")
    
    # Execute Pipeline
    result = engine.execute_pipeline(
        prompt_str=goal_desc,
        provider=provider,
        raw_context_data=raw_context,
        system_prompt_template="You are a personal software engineer agent. Complete the goal efficiently.",
        constraints=["Write clean Python code", "Always return standard responses"]
    )

    # Visual Stage Outputs (Mandatory Format)
    print("\n==================================================")
    print("COGNITIVE PIPELINE RESULT REVIEW")
    print("==================================================")
    
    print(f"Goal:\n    {result['goal']['description']}\n")
    print(f"Intent:\n    {result['intent']['intent'].capitalize()} (Confidence: {result['intent']['confidence']})\n")
    print(f"Planning:\n    Strategy: {result['plan'].strategy}\n    Steps: {len(result['plan'].steps)} steps generated\n")
    
    # Calculate approximate tokens in compiled prompts
    system_tokens = (len(result['prompt'].system_prompt) + 3) // 4
    user_tokens = (len(result['prompt'].user_prompt) + 3) // 4
    total_prompt_tokens = system_tokens + user_tokens
    
    print(f"Context:")
    print(f"    {len(result['context'].memory)} memory items")
    print(f"    {len(result['context'].tools.get('available', []))} available tools\n")
    
    print(f"Prompt:\n    {total_prompt_tokens} tokens (approx compiled size)\n")
    print(f"Model:\n    {result['routed_model']} (executed on {provider.model_name})\n")
    
    # Format response preview
    response_content = result['response'].content
    indented_response = "\n".join("    " + line for line in response_content.splitlines()[:15])
    if len(response_content.splitlines()) > 15:
        indented_response += "\n    ... [truncated for display]"
        
    print(f"Response:\n{indented_response}\n")
    
    usage = result['response'].token_usage
    if usage:
        print(f"Token Usage:\n    Input: {usage.input_tokens} | Output: {usage.output_tokens} | Total: {usage.total_tokens}\n")

    print(f"Reflection:")
    print(f"    Confidence Score: {result['reflection']['score']}")
    print(f"    Reasoning Review: {result['reflection']['reason']}")
    print("==================================================")

    provider.shutdown()

if __name__ == "__main__":
    main()
