import pytest
from app.core.container import Container
from app.core.service_lifetime import ServiceLifetime
from app.core.exceptions import (
    CircularDependencyException, DependencyValidationException, DIException
)

class DepC:
    def __init__(self):
        pass

class DepB:
    def __init__(self, c: DepC):
        self.c = c

class DepA:
    def __init__(self, b: DepB):
        self.b = b

# Circular test classes
class CircY:
    def __init__(self, x: "CircX"):
        self.x = x

class CircX:
    def __init__(self, y: CircY):
        self.y = y

def test_container_registration_and_validation():
    container = Container()
    
    container.register(DepC, DepC, ServiceLifetime.SINGLETON)
    container.register(DepB, DepB, ServiceLifetime.SINGLETON)
    container.register(DepA, DepA, ServiceLifetime.SINGLETON)
    
    # Validation passes
    container.validate()
    
    # Constructor injection resolution
    a = container.resolve(DepA)
    assert isinstance(a, DepA)
    assert isinstance(a.b, DepB)
    assert isinstance(a.b.c, DepC)

def test_container_circular_detection():
    container = Container()
    container.register(CircX, CircX, ServiceLifetime.SINGLETON)
    container.register(CircY, CircY, ServiceLifetime.SINGLETON)
    
    with pytest.raises(CircularDependencyException):
        container.validate()

def test_container_duplicate_detection():
    container = Container()
    container.register(DepC, DepC)
    with pytest.raises(DependencyValidationException):
        container.register(DepC, DepC)

def test_container_missing_detection():
    container = Container()
    container.register(DepB, DepB) # requires DepC which is not registered
    with pytest.raises(DependencyValidationException):
        container.validate()

def test_container_freeze_checks():
    container = Container()
    container.register(DepC, DepC)
    container.freeze()
    
    assert container.is_frozen() is True
    
    with pytest.raises(DIException):
        container.register(DepB, DepB)

def test_container_scoped_lifetime():
    container = Container()
    container.register(DepC, DepC, ServiceLifetime.SCOPED)
    
    c1 = container.resolve(DepC)
    c2 = container.resolve(DepC)
    assert c1 == c2 # matches within same scope
    
    container.clear_scope()
    c3 = container.resolve(DepC)
    assert c1 != c3 # reconstructed after clear scope
