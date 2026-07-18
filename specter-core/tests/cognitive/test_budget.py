import pytest
from app.cognitive.token_budget import TokenBudgetTracker
from app.cognitive.exceptions import TokenBudgetExceededException

def test_token_prioritization():
    # Setup tracker with tight budget of 15 tokens (approx 60 chars)
    tracker = TokenBudgetTracker(max_tokens=20)
    
    context_data = {
        "goal": "Critical task",                # priority: CRITICAL
        "working_memory": "Notes" * 10,         # priority: HIGH (approx 50 chars -> 12 tokens)
        "conversation": {                       # priority: MEDIUM
            "messages": [
                {"role": "user", "content": "hello world conversation history"}
            ]
        },
        "plugins": "Plugin info here" * 10      # priority: LOW
    }
    
    allocated = tracker.allocate_and_prioritize(context_data)
    
    # Critical should always be included
    assert "goal" in allocated
    
    # Low priority item (plugins) should be dropped to fit within budget limits
    assert "plugins" not in allocated

def test_token_budget_exceeded():
    # Extremely small budget where even critical components can't fit
    tracker = TokenBudgetTracker(max_tokens=1)
    
    context_data = {
        "goal": "very large goal description that exceeds bounds"
    }
    
    with pytest.raises(TokenBudgetExceededException):
        tracker.allocate_and_prioritize(context_data)
