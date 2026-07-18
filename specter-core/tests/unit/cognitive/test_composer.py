import pytest
from app.cognitive.prompt_composer import PromptComposer
from app.cognitive.schemas import Context

def test_prompt_composer():
    composer = PromptComposer()
    
    context = Context(
        goal={"description": "Solve bug"},
        task={"description": "Refactor router"},
        memory={"working": "Working notes", "long_term": "Long term archive"},
        conversation={"messages": [{"role": "user", "content": "hello"}]},
        events={},
        plugins={},
        tools={"available": ["Terminal", "Filesystem"]},
        environment={}
    )
    
    prompt = composer.compose(
        context=context,
        system_prompt_template="You are a personal OS agent.",
        constraints=["Do not make web calls", "Stay local"]
    )
    
    # System Prompt contains template and constraints
    assert "You are a personal OS agent." in prompt.system_prompt
    assert "Do not make web calls" in prompt.system_prompt
    
    # User Prompt contains goal, task, memory, tools, and history
    assert "Solve bug" in prompt.user_prompt
    assert "Refactor router" in prompt.user_prompt
    assert "Working notes" in prompt.user_prompt
    assert "Terminal, Filesystem" in prompt.user_prompt
    assert "[user]: hello" in prompt.user_prompt
