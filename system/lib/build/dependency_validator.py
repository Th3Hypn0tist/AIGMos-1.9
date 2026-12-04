# deps: []
# libs: ["DEPENDENCY_REGISTRY"]
# target: CP
"""Static validation of an explicitly selected source composition.

UNLOCKED: A19-017..020, 049..053. No source execution, permissions,
CodeMarkup transformation, or device compatibility proof.
"""

import ast
from system.lib.build.dependency_registry import DependencyRegistry


class ValidationError(ValueError):
    pass


def _fail(path, message):
    raise ValidationError(path + ": " + message)


def _allowed(source, target, explicit):
    a, b = source.category, target.category
    pair = (source.identity, target.identity)
    if source.identity == target.identity or b == "boot":
        return False
    if b.startswith("external_"):
        return a == "user"
    if a.startswith("external_"):
        return False
    if a == "boot":
        return True
    if b == "system_lib":
        # Shared ERROR is explicitly available across layers. Other
        # library interfaces require an explicit permitted binding.
        return target.identity == "ERROR" or pair in explicit
    if b == "hardcore":
        # Private HC.STATE is never a direct Core/System/User interface.
        if target.identity == "HC.STATE" and a != "hardcore":
            return False
        return pair in explicit
    if a == "system" and b == "core":
        return True
    if a == "aigm_user" and b in ("core", "system"):
        return True
    if a == "user" and b in ("core", "system", "aigm_user", "user"):
        return True
    return False


def _module(path):
    name = path[:-3].replace("/", ".")
    return name[:-9] if name.endswith(".__init__") else name


def _closure(graph):
    done = {}
    active = set()

    def visit(node):
        if node in active:
            _fail(node, "Dependency cycle")
        if node in done:
            return done[node]
        active.add(node)
        reached = set()
        for child in sorted(graph.get(node, ())):
            reached.add(child)
            reached.update(visit(child))
        active.remove(node)
        done[node] = reached
        return reached

    for node in sorted(graph):
        visit(node)
    return done


def validate(registry, paths, target, *, allowed_interfaces=(),
             platform_modules=(), external_imports=None, external_targets=None):
    """Validate emitted/ordinary Python sources, selected explicitly.

    allowed_interfaces lists trusted (consumer, provider) pairs for HC
    and System Lib APIs. It cannot authorize prohibited module layers.
    platform_modules lists platform-approved stdlib/builtin import roots.
    External import names and target availability are explicit inputs.
    Returns declared/derived edges and actual static import provenance.
    """
    if not isinstance(registry, DependencyRegistry) or target not in ("CP", "MP"):
        raise ValidationError("Invalid validation inputs")
    paths = tuple(paths)
    if len(set(paths)) != len(paths):
        raise ValidationError("Duplicate selected path")
    explicit = set(allowed_interfaces)
    platform = set(platform_modules)
    external_imports = dict(external_imports or {})
    external_targets = dict(external_targets or {})
    providers = {p.identity: p for p in registry.providers()}
    all_sources = {s.path: s for s in registry.sources()}
    all_modules = {}
    for path in sorted(all_sources):
        name = _module(path)
        if name in all_modules:
            _fail(path, "Ambiguous Python module name")
        all_modules[name] = path
    selected = {}
    for path in sorted(paths):
        if path not in all_sources:
            _fail(path, "Unknown source")
        item = all_sources[path]
        if target not in item.targets:
            _fail(path, "Incompatible target")
        if item.prune:
            _fail(path, "Unresolved CodeMarkup; emit selected code first")
        selected[path] = item
    owners = {item.owner for item in selected.values()}
    graph = {owner: set() for owner in owners}
    file_graph = {path: set() for path in selected}
    declared = []
    actual = []
    for path, item in selected.items():
        source = providers[item.owner]
        for kind, ids in (("deps", item.deps), ("libs", item.libs)):
            for identity in ids:
                dest = providers.get(identity)
                if dest is None or dest.kind != kind:
                    _fail(path, "Unknown or misclassified dependency: " + identity)
                if not _allowed(source, dest, explicit):
                    _fail(path, "Forbidden dependency: " + identity)
                if dest.category.startswith("external_"):
                    if target not in external_targets.get(identity, ()):
                        _fail(path, "Unavailable external provider: " + identity)
                elif identity not in owners:
                    _fail(path, "Missing selected provider: " + identity)
                graph[item.owner].add(identity)
                declared.append((path, item.owner, kind, identity))

    def check_import(item, name, line):
        path = item.path
        # A registered internal source always takes precedence over a
        # platform allowlist; an omitted internal file must fail.
        parts = name.split(".")
        prefixes = [".".join(parts[:i]) for i in range(1, len(parts) + 1)]
        matches = [all_modules[p] for p in prefixes if p in all_modules]
        if name in all_modules:
            for dependency in matches:
                if dependency not in selected:
                    _fail(path, "Import not in selected composition: " + dependency)
                dest = selected[dependency]
                if dependency != path:
                    file_graph[path].add(dependency)
                if dest.owner != item.owner and dest.owner not in item.deps + item.libs:
                    _fail(path, "Undeclared import: " + dest.owner)
                actual.append((path, line, name, dest.owner))
            return
        if matches or any(m.startswith(name + ".") for m in all_modules):
            _fail(path, "Unresolved internal import: " + name)
        external = next((external_imports[p] for p in reversed(prefixes)
                         if p in external_imports), None)
        if external is not None:
            dest = providers.get(external)
            if (dest is None or not dest.category.startswith("external_")
                    or external not in item.deps + item.libs):
                _fail(path, "Undeclared external import: " + name)
            actual.append((path, line, name, external))
            return
        if parts[0] not in platform:
            _fail(path, "Unresolved import: " + name)

    for path, item in selected.items():
        try:
            tree = ast.parse(item.text, filename=path)
            compile(tree, path, "exec")
        except (SyntaxError, ValueError):
            _fail(path, "Invalid Python source")
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    check_import(item, alias.name, node.lineno)
            elif isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    package = _module(path).split(".")
                    if not path.endswith("/__init__.py"):
                        package.pop()
                    if node.level > len(package):
                        _fail(path, "Relative import outside package")
                    base = ".".join(package[:len(package)-node.level+1] + ([base] if base else []))
                for alias in node.names:
                    if alias.name == "*":
                        _fail(path, "Wildcard import is unresolved")
                    child = base + "." + alias.name
                    if child in all_modules:
                        check_import(item, child, node.lineno)
                    else:
                        check_import(item, base, node.lineno)
            elif isinstance(node, ast.Call):
                func = node.func
                if ((isinstance(func, ast.Name) and func.id in ("__import__", "eval", "exec", "import_module"))
                        or (isinstance(func, ast.Attribute) and func.attr in ("__import__", "import_module"))):
                    _fail(path, "Unresolved dynamic execution/import")
    reachable = _closure(graph)
    _closure(file_graph)
    for owner in sorted(owners):
        if providers[owner].category == "core":
            if any(providers[dep].category == "core" for dep in reachable[owner]):
                _fail(owner, "Transitive Core Module dependency")
    derived = tuple((owner, dest) for owner in sorted(owners)
                    for dest in sorted(reachable[owner] - graph[owner]))
    return {"target": target, "paths": tuple(sorted(selected)),
            "declared": tuple(declared), "derived": derived,
            "imports": tuple(sorted(set(actual)))}
