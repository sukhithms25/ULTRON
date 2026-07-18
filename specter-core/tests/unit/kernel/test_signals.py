from app.kernel.signals import CancellationToken

def test_token_starts_uncancelled():
    token = CancellationToken()
    assert token.is_cancellation_requested is False

def test_cancel_sets_flag():
    token = CancellationToken()
    token.cancel()
    assert token.is_cancellation_requested is True

def test_cancel_invokes_callbacks():
    results = []
    token = CancellationToken()
    token.register_callback(lambda: results.append("called"))
    token.cancel()
    assert results == ["called"]

def test_register_after_cancel_fires_immediately():
    results = []
    token = CancellationToken()
    token.cancel()
    token.register_callback(lambda: results.append("immediate"))
    assert results == ["immediate"]

def test_cancel_is_idempotent():
    results = []
    token = CancellationToken()
    token.register_callback(lambda: results.append("once"))
    token.cancel()
    token.cancel()  # Second call should not re-fire
    assert results == ["once"]
