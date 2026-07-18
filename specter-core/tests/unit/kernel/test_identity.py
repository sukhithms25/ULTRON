import uuid as uuid_lib
from app.kernel.identity import IdentityProvider

def test_uuid_is_valid_v4():
    uid = IdentityProvider.generate_uuid()
    parsed = uuid_lib.UUID(uid)
    assert parsed.version == 4

def test_trace_id_is_32_hex_chars():
    trace_id = IdentityProvider.generate_trace_id()
    assert len(trace_id) == 32
    assert all(c in "0123456789abcdef" for c in trace_id)

def test_span_id_is_16_hex_chars():
    span_id = IdentityProvider.generate_span_id()
    assert len(span_id) == 16
    assert all(c in "0123456789abcdef" for c in span_id)

def test_uuids_are_unique():
    ids = {IdentityProvider.generate_uuid() for _ in range(100)}
    assert len(ids) == 100
