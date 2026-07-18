import pytest
from app.kernel.resource_manager import ResourceManager
from app.kernel.schemas import ResourceDescriptor
from app.kernel.exceptions import ResourceConflictException, ResourceNotFoundException

def _make_descriptor(rid="res-001"):
    return ResourceDescriptor(
        resource_id=rid,
        resource_type="file_handle",
        name="test_resource"
    )

def test_register_and_list():
    manager = ResourceManager()
    released = []
    manager.register_resource(_make_descriptor(), lambda: released.append("r1"))
    resources = manager.list_resources()
    assert len(resources) == 1
    assert resources[0].resource_id == "res-001"

def test_release_triggers_callback():
    manager = ResourceManager()
    released = []
    manager.register_resource(_make_descriptor(), lambda: released.append("released"))
    manager.release_resource("res-001")
    assert released == ["released"]
    assert len(manager.list_resources()) == 0

def test_release_all_triggers_all():
    manager = ResourceManager()
    log = []
    manager.register_resource(_make_descriptor("r1"), lambda: log.append("r1"))
    manager.register_resource(_make_descriptor("r2"), lambda: log.append("r2"))
    manager.release_all()
    assert set(log) == {"r1", "r2"}

def test_duplicate_registration_raises():
    manager = ResourceManager()
    manager.register_resource(_make_descriptor(), lambda: None)
    with pytest.raises(ResourceConflictException):
        manager.register_resource(_make_descriptor(), lambda: None)

def test_unknown_release_raises():
    manager = ResourceManager()
    with pytest.raises(ResourceNotFoundException):
        manager.release_resource("does-not-exist")

def test_get_resource_returns_descriptor():
    manager = ResourceManager()
    desc = _make_descriptor("r-fetch")
    manager.register_resource(desc, lambda: None)
    fetched = manager.get_resource("r-fetch")
    assert fetched.name == "test_resource"
