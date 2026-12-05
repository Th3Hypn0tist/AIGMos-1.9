# deps: []
# libs: []
# target: CP
"""Builder source inventory. A19-020/049..052, CMI-002/004.

UNLOCKED: explicit provider identities; source headers alone declare edges.
No code imports from the inventory, graph policy or runtime authorization.
The caller pins a header dialect per source from a trusted snapshot.
"""

import hashlib
import json
from dataclasses import dataclass


LEGACY = "0.2.0"
MARKUP_CANDIDATE = "codemarkup-0.1.0-candidate"
_CLASSES = {
    "hardcore": "deps", "core": "deps", "system": "deps",
    "aigm_user": "deps", "user": "deps", "system_lib": "libs",
    "external_module": "deps", "external_lib": "libs",
    "boot": "deps",
}


@dataclass(frozen=True)
class Provider:
    identity: str
    category: str
    kind: str


@dataclass(frozen=True)
class Source:
    path: str
    owner: str
    dialect: str
    sha256: str
    deps: tuple
    libs: tuple
    target: str
    targets: tuple
    prune: tuple
    text: str


def _identifier(value):
    if type(value) is not str or not value or any(c.isspace() for c in value):
        raise ValueError("Invalid dependency identity")
    return value


def _array(line, name):
    prefix = "# " + name + ": "
    if not line.startswith(prefix):
        raise ValueError("Missing or misplaced " + name + " header")
    values = json.loads(line[len(prefix):])
    if type(values) is not list:
        raise ValueError(name + " must be a JSON string array")
    values = tuple(_identifier(value) for value in values)
    if len(set(values)) != len(values):
        raise ValueError("Duplicate " + name + " identity")
    return values


def _path(path):
    if (type(path) is not str or not path or "\\" in path or ":" in path
            or "\x00" in path or any(p in ("", ".", "..") for p in path.split("/"))
            or not path.endswith(".py")):
        raise ValueError("Expected repository-relative Python source path")
    return path


def parse_header(raw, dialect):
    """Read the pinned header without inventing a source owner."""
    if type(raw) is not bytes:
        raise ValueError("Source snapshot must be bytes")
    source = raw.decode("utf-8")
    lines = source.splitlines()
    if len(lines) < 3:
        raise ValueError("Incomplete source header")
    deps = _array(lines[0], "deps")
    libs = _array(lines[1], "libs")
    if set(deps).intersection(libs):
        raise ValueError("Dependency declared in both categories")
    prefix = "# target: "
    if not lines[2].startswith(prefix):
        raise ValueError("Missing or misplaced target header")
    target = lines[2][len(prefix):]
    if dialect == LEGACY:
        allowed = {"MP": ("MP", "CP"), "CP": ("CP",)}
    elif dialect == MARKUP_CANDIDATE:
        allowed = {"MP": ("MP",), "CP": ("CP",), "BOTH": ("MP", "CP")}
    else:
        raise ValueError("Unknown header dialect")
    if target not in allowed:
        raise ValueError("Invalid target for pinned dialect")
    prune = ()
    if len(lines) > 3 and lines[3].startswith("# prune:"):
        if dialect != MARKUP_CANDIDATE:
            raise ValueError("Prune requires explicit markup dialect")
        prune = _array(lines[3], "prune")
    return source, deps, libs, target, allowed[target], prune


class DependencyRegistry:
    def __init__(self):
        self._providers = {}
        self._sources = {}

    def register_provider(self, identity, category):
        identity = _identifier(identity)
        if identity in self._providers:
            raise ValueError("Duplicate provider identity")
        if category not in _CLASSES:
            raise ValueError("Unknown provider category")
        provider = Provider(identity, category, _CLASSES[category])
        self._providers[identity] = provider
        return provider

    def provider(self, identity):
        return self._providers[identity]

    def providers(self):
        return tuple(self._providers[key] for key in sorted(self._providers))

    def add_source(self, path, owner, raw, dialect):
        path = _path(path)
        if path in self._sources:
            raise ValueError("Duplicate source path")
        provider = self.provider(owner)
        if provider.category.startswith("external_"):
            raise ValueError("External provider is not owned source")
        source, deps, libs, target, targets, prune = parse_header(raw, dialect)
        entry = Source(path, owner, dialect, hashlib.sha256(raw).hexdigest(),
                       deps, libs, target, targets, prune, source)
        self._sources[path] = entry
        return entry

    def source(self, path):
        return self._sources[path]

    def sources(self):
        return tuple(self._sources[path] for path in sorted(self._sources))

    def declared_edges(self):
        """(source path, owner, category, target ID), not resolved edges."""
        return tuple((item.path, item.owner, kind, identity)
                     for item in self.sources()
                     for kind, values in (("deps", item.deps), ("libs", item.libs))
                     for identity in values)
