import inspect
import typing
from typing import Dict, Any, Type, Tuple, Callable, List, Set
from app.core.service_lifetime import ServiceLifetime
from app.core.exceptions import DIException, DependencyValidationException, CircularDependencyException
from app.core.module import Module

def _get_underlying_type(annotation: Any) -> Any:
    """Extracts type T from Union[T, None] or Optional[T]."""
    origin = getattr(annotation, "__origin__", None)
    if origin is typing.Union or (hasattr(typing, "UnionType") and origin is getattr(typing, "UnionType")):
        args = [arg for arg in annotation.__args__ if arg is not type(None)]
        if args:
            return args[0]
    return annotation

class Container:
    """The Composition Root DI container supporting constructor injection, validation, and scopes."""

    def __init__(self):
        # Maps interface -> (callable/implementation, lifetime)
        self._registrations: Dict[Type, Tuple[Any, ServiceLifetime]] = {}
        self._singletons: Dict[Type, Any] = {}
        self._scoped: Dict[Type, Any] = {}
        self._frozen = False

    def register(self, interface_type: Type, implementation: Any, lifetime: ServiceLifetime = ServiceLifetime.SINGLETON) -> None:
        """Binds interface type to an implementation with a specified lifetime constraint."""
        if self._frozen:
            raise DIException("Container is frozen and cannot be modified.")
        if interface_type in self._registrations:
            raise DependencyValidationException(f"Duplicate registration detected for '{interface_type.__name__}'")
        self._registrations[interface_type] = (implementation, lifetime)

    def register_instance(self, interface_type: Type, instance: Any) -> None:
        """Binds interface type directly to constructed instance as SINGLETON."""
        if self._frozen:
            raise DIException("Container is frozen and cannot be modified.")
        if interface_type in self._registrations:
            raise DependencyValidationException(f"Duplicate registration detected for '{interface_type.__name__}'")
        self._registrations[interface_type] = (instance, ServiceLifetime.SINGLETON)
        self._singletons[interface_type] = instance

    def install(self, module: Module) -> None:
        """Invokes a module installer to register its package bindings."""
        if self._frozen:
            raise DIException("Container is frozen and cannot be modified.")
        module.install(self)

    def freeze(self) -> None:
        """Freezes container, preventing further changes at runtime."""
        self._frozen = True

    def is_frozen(self) -> bool:
        """Returns True if the container is frozen."""
        return self._frozen

    def _is_registered(self, dep_type: Any) -> bool:
        """Checks if dep_type is registered, handling string forward references."""
        dep_type = _get_underlying_type(dep_type)
        if isinstance(dep_type, str):
            return any(t.__name__ == dep_type for t in self._registrations.keys())
        return dep_type in self._registrations

    def _get_registered_type(self, dep_type: Any) -> Any:
        """Returns the registered type matching dep_type, supporting string matches."""
        dep_type = _get_underlying_type(dep_type)
        if isinstance(dep_type, str):
            for t in self._registrations.keys():
                if t.__name__ == dep_type:
                    return t
        return dep_type if dep_type in self._registrations else None

    def resolve(self, interface_type: Type) -> Any:
        """Resolves instance dynamically using constructor injection dependencies."""
        interface_type = _get_underlying_type(interface_type)
        
        if interface_type in self._singletons:
            return self._singletons[interface_type]
        if interface_type in self._scoped:
            return self._scoped[interface_type]

        actual_type = self._get_registered_type(interface_type)
        if not actual_type:
            raise DependencyValidationException(f"No registration found satisfying interface '{interface_type.__name__}'")

        impl, lifetime = self._registrations[actual_type]

        # If implementation is not a callable class/function, return it directly
        if not callable(impl) or (inspect.isclass(impl) is False and not inspect.isfunction(impl)):
            return impl

        # Constructor Injection
        sig = inspect.signature(impl)
        dependencies = []
        for param_name, param in sig.parameters.items():
            if param.annotation == inspect.Parameter.empty:
                continue
            dep_type = param.annotation
            
            # Support optional / default parameters
            if not self._is_registered(dep_type) and param.default != inspect.Parameter.empty:
                dependencies.append(param.default)
                continue

            dependencies.append(self.resolve(dep_type))

        instance = impl(*dependencies)

        if lifetime == ServiceLifetime.SINGLETON:
            self._singletons[actual_type] = instance
        elif lifetime == ServiceLifetime.SCOPED:
            self._scoped[actual_type] = instance

        return instance

    def _is_injectable(self, dep_type: Any) -> bool:
        """Returns True if the dependency type is injectable (skips primitives and typing constructs)."""
        if dep_type in [str, int, float, dict, list, bool, tuple, set]:
            return False
        module_name = getattr(dep_type, "__module__", "")
        if module_name in ["typing", "typing_extensions"]:
            return False
        name = str(dep_type)
        if name.startswith("typing.") or name.startswith("Union["):
            return False
        return True

    def validate(self) -> None:
        """Validates registrations for circular dependencies, missing dependencies, and lifetime mismatches."""
        # 1. missing registrations & lifetime mismatches validation
        for interface_type, (impl, lifetime) in self._registrations.items():
            if not callable(impl) or (inspect.isclass(impl) is False and not inspect.isfunction(impl)):
                continue
            sig = inspect.signature(impl)
            for param_name, param in sig.parameters.items():
                if param.annotation == inspect.Parameter.empty:
                    continue
                dep_type = _get_underlying_type(param.annotation)
                
                # Skip primitive types and typing constructs
                if not self._is_injectable(dep_type):
                    continue
                
                # Skip optional parameters
                if param.default != inspect.Parameter.empty:
                    continue
                
                # Check missing
                if not self._is_registered(dep_type):
                    dep_name = dep_type if isinstance(dep_type, str) else dep_type.__name__
                    raise DependencyValidationException(
                        f"Missing dependency: Service '{interface_type.__name__}' requires '{dep_name}', which is not registered."
                    )
                
                # Check lifetime mismatch (Singletons cannot depend on Scoped or Transient services)
                actual_dep_type = self._get_registered_type(dep_type)
                _, dep_lifetime = self._registrations[actual_dep_type]
                if lifetime == ServiceLifetime.SINGLETON and dep_lifetime != ServiceLifetime.SINGLETON:
                    raise DependencyValidationException(
                        f"Invalid lifetime combination: Singleton service '{interface_type.__name__}' depends on non-singleton '{actual_dep_type.__name__}' ({dep_lifetime.value})."
                    )

        # 2. circular dependencies validation using DFS coloring
        # White = unvisited, Gray = visiting, Black = visited
        visited: Dict[Type, int] = {} # Type -> 0 (White), 1 (Gray), 2 (Black)
        
        def dfs_cycle_check(node: Type) -> None:
            visited[node] = 1 # Gray
            impl, _ = self._registrations[node]
            if callable(impl) and (inspect.isclass(impl) or inspect.isfunction(impl)):
                sig = inspect.signature(impl)
                for param_name, param in sig.parameters.items():
                    if param.annotation == inspect.Parameter.empty:
                        continue
                    if param.default != inspect.Parameter.empty:
                        continue
                    dep_type = _get_underlying_type(param.annotation)
                    if not self._is_injectable(dep_type):
                        continue
                    actual_dep_type = self._get_registered_type(dep_type)
                    if not actual_dep_type:
                        continue
                    state = visited.get(actual_dep_type, 0)
                    if state == 1:
                        raise CircularDependencyException(
                            f"Circular dependency detected involving '{node.__name__}' and '{actual_dep_type.__name__}'"
                        )
                    elif state == 0:
                        dfs_cycle_check(actual_dep_type)
            visited[node] = 2 # Black

        for interface_type in self._registrations.keys():
            if visited.get(interface_type, 0) == 0:
                dfs_cycle_check(interface_type)

    def clear_scope(self) -> None:
        """Disposes SCOPED lifecycle instances."""
        self._scoped.clear()

    def get_registered_types(self) -> List[str]:
        """Lists string representation of registered types."""
        return [t.__name__ for t in self._registrations.keys()]

    def build_dependency_graph(self) -> Dict[str, List[str]]:
        """Maps dependency graph structure for reports."""
        graph = {}
        for interface_type, (impl, _) in self._registrations.items():
            deps = []
            if callable(impl) and (inspect.isclass(impl) or inspect.isfunction(impl)):
                sig = inspect.signature(impl)
                for param in sig.parameters.values():
                    if param.annotation != inspect.Parameter.empty:
                        dep_type = _get_underlying_type(param.annotation)
                        if self._is_injectable(dep_type):
                            name = dep_type if isinstance(dep_type, str) else dep_type.__name__
                            deps.append(name)
            graph[interface_type.__name__] = deps
        return graph
