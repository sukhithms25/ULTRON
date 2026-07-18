import os
import ast
import sys

# Define layers
HIGH_LEVEL = {"app.core", "app.pipeline", "app.execution", "app.api"}
LOW_LEVEL = {
    "app.events", "app.memory", "app.tools", "app.utils", 
    "app.config", "app.di", "app.messages", "app.permissions", 
    "app.context", "app.models"
}

def parse_imports(file_path: str, src_root: str) -> list[str]:
    """
    Parses all 'app.xxx' imports inside a python file using ast.
    """
    imports = []
    with open(file_path, "r") as f:
        try:
            tree = ast.parse(f.read(), filename=file_path)
        except SyntaxError:
            return []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("app."):
                    imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module and node.module.startswith("app."):
                imports.append(node.module)
            elif node.module == "app":
                # e.g., from app import events
                for alias in node.names:
                    imports.append(f"app.{alias.name}")
    return imports

def build_dependency_graph(app_dir: str) -> dict[str, set[str]]:
    graph = {}
    src_root = os.path.dirname(app_dir)
    
    for root, _, files in os.walk(app_dir):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                # Convert path to module name
                rel_path = os.path.relpath(file_path, src_root)
                module_parts = os.path.splitext(rel_path)[0].split(os.sep)
                module_name = ".".join(module_parts)
                
                # Simplify to package level (e.g. app.events.bus -> app.events)
                pkg_parts = module_name.split(".")
                if len(pkg_parts) > 2:
                    pkg_name = ".".join(pkg_parts[:2])
                else:
                    pkg_name = module_name
                    
                if pkg_name not in graph:
                    graph[pkg_name] = set()
                    
                imports = parse_imports(file_path, src_root)
                for imp in imports:
                    imp_parts = imp.split(".")
                    if len(imp_parts) > 2:
                        imp_pkg = ".".join(imp_parts[:2])
                    else:
                        imp_pkg = imp
                    if imp_pkg != pkg_name:  # Avoid self-loops
                        graph[pkg_name].add(imp_pkg)
                        
    return graph

def check_cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    visited = {}
    path = []
    cycles = []

    def dfs(node):
        visited[node] = 1  # visiting
        path.append(node)
        for neighbor in graph.get(node, []):
            if visited.get(neighbor) == 1:
                # Cycle found
                cycle_start = path.index(neighbor)
                cycles.append(path[cycle_start:] + [neighbor])
            elif neighbor not in visited:
                dfs(neighbor)
        path.pop()
        visited[node] = 2  # visited

    for n in graph:
        if n not in visited:
            dfs(n)
            
    return cycles

def check_boundary_violations(graph: dict[str, set[str]]) -> list[str]:
    violations = []
    for src, targets in graph.items():
        # Check if source is a low-level module
        if src in LOW_LEVEL:
            for target in targets:
                # Check if target is a high-level module
                if target in HIGH_LEVEL:
                    violations.append(
                        f"Boundary Violation: Low-level '{src}' imports high-level '{target}'"
                    )
    return violations

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    app_dir = os.path.join(os.path.dirname(script_dir), "app")
    
    print(f"Analyzing app package dependencies at: {app_dir}")
    graph = build_dependency_graph(app_dir)
    
    print("\nDependency Graph:")
    for src, targets in sorted(graph.items()):
        print(f"  {src} -> {list(targets)}")
        
    cycles = check_cycles(graph)
    violations = check_boundary_violations(graph)
    
    if cycles:
        print("\n[ERROR] Circular Dependencies Found:")
        for c in cycles:
            print(f"  Cycle: {' -> '.join(c)}")
    else:
        print("\n[SUCCESS] No Circular Dependencies Found.")
        
    if violations:
        print("\n[ERROR] Boundary Layer Violations Found:")
        for v in violations:
            print(f"  {v}")
    else:
        print("[SUCCESS] Layer boundaries intact. No layer violations.")
        
    if cycles or violations:
        sys.exit(1)
    else:
        print("\nValidation complete. Architecture is clean.")
        sys.exit(0)

if __name__ == "__main__":
    main()
