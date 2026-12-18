# deps: []
# libs: ["DEPENDENCY_REGISTRY", "DEPENDENCY_VALIDATOR", "MODULE_MANIFEST"]
# target: CP
"""Bounded local source snapshot and selected artifact emission.

The source header remains dependency authority. Ownership and allowed
interfaces are explicit trusted inputs. This stage accepts ordinary
source only, not unresolved CodeMarkup. No network or source execution.
"""
import hashlib
import json
from pathlib import Path
from system.lib.build.dependency_registry import DependencyRegistry, LEGACY, parse_header
from system.lib.build.dependency_validator import validate, ValidationError


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _json(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


class Snapshot:
    def __init__(self, root):
        root = Path(root)
        system = root / "system"
        if system.is_symlink() or not system.is_dir():
            raise ValueError("Explicit system source root required")
        self._root = root.resolve()
        self._files = {}
        total = 0
        for path in sorted(system.rglob("*")):
            relative = path.relative_to(root)
            if path.is_symlink():
                raise ValueError("Symlink in source inventory")
            if "__pycache__" in relative.parts or path.suffix in (".pyc", ".pyo"):
                continue
            if path.is_dir():
                continue
            if not path.is_file():
                raise ValueError("Nonregular source inventory entry")
            with path.open("rb") as stream:
                raw = stream.read(16777217)
            total += len(raw)
            if len(raw) > 16777216 or total > 67108864:
                raise ValueError("Source snapshot exceeds bound")
            self._files[relative.as_posix()] = raw
        self._hashes = {path: _sha(raw) for path, raw in sorted(self._files.items())}
        self.identity = _sha(_json(self._hashes).encode("ascii"))

    def inventory(self, dialect=LEGACY):
        """Whole system-tree inventory; header parse is not graph validation."""
        headers, errors = {}, {}
        for path, raw in sorted(self._files.items()):
            if not path.endswith(".py"):
                continue
            try:
                _, deps, libs, target, targets, prune = parse_header(raw, dialect)
                headers[path] = {"deps": deps, "libs": libs, "target": target,
                                 "targets": targets, "prune": prune}
            except (ValueError, UnicodeError) as error:
                errors[path] = str(error)
        return {"snapshot_sha256": self.identity, "files": dict(self._hashes),
                "header_dialect": dialect, "headers": headers, "header_errors": errors}

    def select(self, ownership, categories, roots, target, *, allowed_interfaces,
               platform_modules, dialect=LEGACY, manifest_spec=None, manifest_paths=None, adapter_registry=None):
        """Resolve whole-owner closure from selected file headers, then validate.

        Ownership is path -> existing/proposed provider identity, not a
        second edge list. A provider with missing mapped sources fails.
        Unmapped snapshot paths stay visible as excluded, not validated.
        """
        if (manifest_spec is None) != (manifest_paths is None):
            raise ValidationError("Explicit manifest spec and paths must be supplied together")
        if adapter_registry is not None and manifest_spec is None:
            raise ValidationError("Adapter profile evidence requires explicit manifest preflight")
        registry = DependencyRegistry()
        for identity, category in sorted(categories.items()):
            registry.register_provider(identity, category)
        by_owner = {}
        for path, owner in sorted(ownership.items()):
            if path not in self._files:
                raise ValidationError("Mapped source missing: " + path)
            registry.add_source(path, owner, self._files[path], dialect)
            by_owner.setdefault(owner, []).append(path)
        owners, paths = set(), set()
        roots = tuple(roots)
        pending = set(roots)
        if not pending:
            raise ValidationError("Explicit build roots required")
        while pending:
            owner = min(pending)
            pending.remove(owner)
            if owner in owners:
                continue
            if owner not in by_owner:
                raise ValidationError("Missing selected provider source: " + owner)
            owners.add(owner)
            for path in by_owner[owner]:
                paths.add(path)
                item = registry.source(path)
                pending.update(set(item.deps + item.libs) - owners)
        report = validate(registry, tuple(sorted(paths)), target,
                          allowed_interfaces=allowed_interfaces,
                          platform_modules=platform_modules)
        selected = {path: self._hashes[path] for path in sorted(paths)}
        result = {"snapshot_sha256": self.identity, "header_dialect": dialect,
                "roots": sorted(set(roots)), "owners": sorted(owners),
                "selected": selected,
                "excluded": {path: digest for path, digest in self._hashes.items()
                             if path not in selected},
                "unmapped_python": sorted(path for path in self._files
                                          if path.endswith(".py") and path not in ownership),
                "validation": report,
                "scope": "selected_whole_source_closure_only"}
        if manifest_spec is not None:
            from system.lib.build.module_manifest import ManifestSpec, ManifestError
            if not isinstance(manifest_spec, ManifestSpec) or type(manifest_paths) is not dict:
                raise ValidationError("Expected pinned ManifestSpec and explicit owner paths")
            expected = {owner for owner in owners if categories[owner] in ("core", "system", "aigm_user", "user")}
            if set(manifest_paths) - set(categories):
                raise ValidationError("Unknown manifest owner")
            chosen = {owner: path for owner, path in manifest_paths.items() if owner in owners}
            if set(chosen) != expected:
                raise ValidationError("Missing or unexpected manifest for selected owner")
            if any(type(path) is not str or path.rsplit("/", 1)[-1] != "module.json"
                   or path not in self._files for path in chosen.values()):
                raise ValidationError("Manifest path must identify a captured module.json")
            if len(set(chosen.values())) != len(chosen):
                raise ValidationError("Duplicate manifest path")
            try:
                result["manifest_preflight"] = manifest_spec.preflight(
                    owners, categories, {owner: self._files[path] for owner, path in chosen.items()},
                    report["declared"], manifest_paths=chosen,
                    selected_sources={path: ownership[path] for path in selected}, files=self._files,
                    adapter_registry=adapter_registry)
            except ManifestError as error:
                raise ValidationError(str(error)) from error
            result["manifest_preflight"]["manifest_files"] = {
                owner: {"path": path, "sha256": self._hashes[path]} for owner, path in sorted(chosen.items())}
            result["scope"] = "selected_source_closure_and_partial_manifest_preflight"
        return result

    def emit(self, output, report):
        """Emit only this validated snapshot's selected source files.

        Output must be a new directory outside the captured system
        tree. No overwrite, rewriting, CodeMarkup or hidden resource
        copy. Report is trusted builder output, not external input.
        """
        # A partial manifest report is not admission. Preserve the existing
        # legacy source-only development path; do not emit a manifest-selected
        # package until all remaining gates have a verified implementation.
        if "manifest_preflight" in report:
            raise ValueError("Manifest admission incomplete; cannot emit selected package")
        output = Path(output).resolve()
        source = self._root / "system"
        if output == self._root or output == source or source in output.parents:
            raise ValueError("Output must be outside source inventory")
        if report["snapshot_sha256"] != self.identity:
            raise ValueError("Source snapshot mismatch")
        if (set(report["selected"]) != set(report["validation"]["paths"])
                or any(self._hashes.get(path) != digest
                       for path, digest in report["selected"].items())):
            raise ValueError("Selected artifact provenance mismatch")
        output.mkdir(parents=False, exist_ok=False)
        for path in sorted(report["selected"]):
            target = output / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(self._files[path])
        (output / "build-report.json").write_text(_json(report) + "\n", encoding="utf-8")
