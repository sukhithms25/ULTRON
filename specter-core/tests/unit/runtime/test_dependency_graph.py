import pytest
from app.runtime.dependency_graph import DependencyGraph, TopologicalResolver
from app.runtime.schemas import ServiceDescriptor
from app.runtime.exceptions import DependencyException

def test_topological_resolver_ok():
    # A has no deps, B depends on A, C depends on B
    desc_a = ServiceDescriptor(service_id="A", display_name="A", version="1", dependencies=[])
    desc_b = ServiceDescriptor(service_id="B", display_name="B", version="1", dependencies=["A"])
    desc_c = ServiceDescriptor(service_id="C", display_name="C", version="1", dependencies=["B"])
    
    graph = DependencyGraph([desc_a, desc_b, desc_c])
    order = TopologicalResolver.resolve(graph)
    
    # Leaves start first: A must start before B, and B before C.
    # Therefore, A comes before B, and B comes before C.
    assert order.index("A") < order.index("B")
    assert order.index("B") < order.index("C")

def test_topological_resolver_circular():
    # A depends on B, B depends on A (Circular)
    desc_a = ServiceDescriptor(service_id="A", display_name="A", version="1", dependencies=["B"])
    desc_b = ServiceDescriptor(service_id="B", display_name="B", version="1", dependencies=["A"])
    
    graph = DependencyGraph([desc_a, desc_b])
    with pytest.raises(DependencyException):
        TopologicalResolver.resolve(graph)

def test_topological_resolver_unsatisfied():
    # A depends on non-existent service Z
    desc_a = ServiceDescriptor(service_id="A", display_name="A", version="1", dependencies=["Z"])
    with pytest.raises(DependencyException):
        DependencyGraph([desc_a])
