import pytest
from app.cognitive.context_builder import ContextBuilder
from app.cognitive.exceptions import CognitiveException

def test_context_builder_allowed_keys():
    builder = ContextBuilder()
    
    # Standard valid context
    valid_data = {
        "goal": {"description": "Write code"},
        "task": {"description": "Write tests"},
        "memory": {"working": "context state"},
        "conversation": {"messages": []},
        "events": {},
        "plugins": {},
        "tools": {},
        "environment": {}
    }
    
    context = builder.build(valid_data)
    assert context.goal == {"description": "Write code"}
    assert context.task == {"description": "Write tests"}

def test_context_builder_unauthorized_keys():
    builder = ContextBuilder()
    
    invalid_data = {
        "goal": {},
        "task": {},
        "unauthorized_key": {"some": "data"}
    }
    
    with pytest.raises(CognitiveException) as excinfo:
        builder.build(invalid_data)
    assert "unauthorized keys" in str(excinfo.value)

def test_context_builder_missing_keys_default():
    builder = ContextBuilder()
    # Missing conversation, memory, events, plugins, tools, environment.
    # It should automatically backfill them with empty dicts/objects to satisfy schema.
    incomplete_data = {
        "goal": {"desc": "hi"},
        "task": {"desc": "bye"}
    }
    context = builder.build(incomplete_data)
    assert context.memory == {}
    assert context.events == {}
    assert context.plugins == {}
