from app.kernel.platform import PlatformDetector

def test_platform_descriptor_fields_populated():
    desc = PlatformDetector.detect_platform()
    assert isinstance(desc.os_name, str) and len(desc.os_name) > 0
    assert isinstance(desc.python_version, str) and len(desc.python_version) > 0
    assert isinstance(desc.arch, str) and len(desc.arch) > 0
    assert isinstance(desc.env_flags, dict)
