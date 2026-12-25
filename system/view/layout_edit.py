# deps: []
# libs: ["PANEL_LIB"]
# target: CP
"""Editable projection of the existing .tmpl parser tree; no extra layout format."""
from system.view.engine import parse_layout, plan_layout, project_web_layout, _ID
from system.lib.panel.catalog import DEFAULTS, allowed


def _children(node):
    return node.get("cells" if node["type"] == "row" else "children", [])


def _node(root, path):
    node = root
    for index in path:
        children = _children(node)
        if type(index) is not int or not 0 <= index < len(children):
            raise ValueError("Invalid layout selection")
        node = children[index]
    return node


def _quoted(value):
    if (type(value) is not str or any(c in value for c in "<>") or
            any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise ValueError("Invalid attribute value")
    for quote in ('"', "'"):
        if quote not in value:
            return quote + value + quote
    raise ValueError("Attribute cannot be represented in .tmpl")


def _serialize(root, specs):
    def tag(name, attrs):
        return "<" + name + "".join(" " + key + "=" + _quoted(value)
                                    for key, value in attrs.items()) + ">"

    def render(node, depth):
        kind = node["type"]
        prefix = "    " * depth
        if kind == "panel":
            name, attrs = specs[node["id"]]
            return [prefix + tag(name, {"id": node["id"], **attrs})]
        if kind == "text":
            return [prefix + node["value"]]
        lines = [prefix + tag(kind, node["attrs"])]
        for child in _children(node):
            lines.extend(render(child, depth + 1))
        lines.append(prefix + "</" + kind + ">")
        return lines

    return "\n".join(render(root, 0)) + "\n"


class LayoutDraft:
    """One local draft; every mutation round-trips the existing parser.

    Includes must be edited in their own source templates. This class
    refuses unresolved include declarations rather than flattening them.
    """

    def __init__(self, raw):
        parse_layout(raw)
        self.raw = raw

    def _parse(self):
        _, specs, root = parse_layout(self.raw)
        return root, {identity: (kind, attrs) for kind, identity, attrs in specs}

    def _commit(self, root, specs):
        candidate = _serialize(root, specs)
        parse_layout(candidate)
        self.raw = candidate

    def items(self):
        root, specs = self._parse()
        result = []

        def visit(node, path):
            kind = node["type"]
            if kind == "panel":
                label = specs[node["id"]][0] + " #" + node["id"]
            elif kind == "text":
                label = "text: " + node["value"]
            else:
                key = {"row": "h", "cell": "w"}.get(kind)
                label = kind + (" " + node["attrs"].get(key, "auto") +
                                ("%" if key in node["attrs"] else "") if key else "")
            result.append((path, kind, label))
            for i, child in enumerate(_children(node)):
                visit(child, path + (i,))
        visit(root, ())
        return tuple(result)

    def details(self, path):
        root, specs = self._parse()
        node = _node(root, path)
        kind = node["type"]
        if kind == "panel":
            name, attrs = specs[node["id"]]
            return name, {"id": node["id"], **attrs}
        return kind, dict(node.get("attrs", {}))

    def insert(self, path, mode, kind, defaults):
        root, specs = self._parse()
        node = _node(root, path)
        if not _ID.fullmatch(kind) or kind in ("layout", "row", "cell", "include"):
            raise ValueError("Invalid selected panel type")
        number = 1
        while kind + "_" + str(number) in specs:
            number += 1
        identity = kind + "_" + str(number)
        specs[identity] = (kind, dict(defaults))
        panel = {"type": "panel", "id": identity}
        cell = {"type": "cell", "attrs": {}, "children": [panel]}
        row = {"type": "row", "attrs": {}, "cells": [cell]}
        node_type = node["type"]
        if mode == "row":
            # A table can contain rows; a cell can contain a nested table.
            if node_type == "row":
                parent = _node(root, path[:-1])
                _children(parent).insert(path[-1]+1, row)
                result = path[:-1] + (path[-1]+1, 0, 0)
            elif node_type in ("layout", "cell"):
                children = _children(node)
                result = path + (len(children), 0, 0)
                children.append(row)
            else:
                raise ValueError("Select layout, row or cell for a row")
        elif mode == "cell":
            if node_type == "cell":
                parent = _node(root, path[:-1])
                _children(parent).insert(path[-1]+1, cell)
                result = path[:-1] + (path[-1]+1, 0)
            elif node_type == "row":
                result = path + (len(node["cells"]), 0)
                node["cells"].append(cell)
            else:
                raise ValueError("Select row or cell for a cell")
        elif mode == "panel":
            if node_type == "cell":
                result = path + (len(node["children"]),)
                node["children"].append(panel)
            elif node_type in ("panel", "text"):
                siblings = _children(_node(root, path[:-1]))
                siblings.insert(path[-1]+1, panel)
                result = path[:-1] + (path[-1]+1,)
            else:
                raise ValueError("Select a cell or its content for a panel")
        else:
            raise ValueError("Unknown placement")
        self._commit(root, specs)
        return result

    def reorder(self, path, delta):
        if not path or delta not in (-1, 1):
            raise ValueError("Select a sibling")
        root, specs = self._parse()
        siblings = _children(_node(root, path[:-1]))
        _node(root, path)
        other = path[-1] + delta
        if not 0 <= other < len(siblings):
            raise ValueError("Already at edge")
        siblings[path[-1]], siblings[other] = siblings[other], siblings[path[-1]]
        self._commit(root, specs)
        return path[:-1] + (other,)

    @staticmethod
    def _prune(node):
        children = _children(node)
        if node["type"] in ("layout", "row", "cell"):
            children[:] = [child for child in children if LayoutDraft._prune(child)]
            return bool(children)
        return True

    def remove(self, path):
        if not path:
            raise ValueError("Cannot remove layout root")
        root, specs = self._parse()
        _node(root, path)
        del _children(_node(root, path[:-1]))[path[-1]]
        self._prune(root)
        self._commit(root, specs)
        return ()

    def move_panel(self, source, target):
        root, specs = self._parse()
        panel = _node(root, source)
        cell = _node(root, target)
        if panel["type"] != "panel" or cell["type"] != "cell":
            raise ValueError("Move requires a panel and a destination cell")
        del _children(_node(root, source[:-1]))[source[-1]]
        cell["children"].append(panel)
        self._prune(root)
        self._commit(root, specs)
        # Recompute after empty container removal; ID remains stable.
        for path, kind, _ in self.items():
            if kind == "panel" and self.details(path)[1]["id"] == panel["id"]:
                return path
        raise ValueError("Moved panel unavailable")

    def attribute(self, path, key, value, allowed_panel_attrs):
        root, specs = self._parse()
        node = _node(root, path)
        kind = node["type"]
        if kind == "panel":
            name, attrs = specs[node["id"]]
            if key not in allowed_panel_attrs.get(name, ()):
                raise ValueError("Panel parameter not selected")
        elif kind in ("layout", "row", "cell"):
            attrs = node["attrs"]
            if key not in {"layout": ("title", "id"), "row": ("h",), "cell": ("w",)}[kind]:
                raise ValueError("Layout parameter not selected")
        else:
            raise ValueError("Text has no editable parameters")
        if value is None:
            attrs.pop(key, None)
        else:
            attrs[key] = value
        self._commit(root, specs)
        return path

    def apply(self, action):
        """One typed, selected edit. No evaluation, execution or storage."""
        fields = {
            "insert": {"mode", "kind"},
            "attribute": {"key", "value"},
            "remove": set(),
            "reorder": {"delta"},
            "move": {"target"},
        }
        if type(action) is not dict or type(action.get("op")) is not str:
            raise ValueError("Invalid layout action")
        op = action["op"]
        if op not in fields or set(action) != {"op", "path"} | fields[op]:
            raise ValueError("Invalid layout action fields")

        def path(value):
            if type(value) is not list or any(type(i) is not int or i < 0 for i in value):
                raise ValueError("Invalid layout selection")
            return tuple(value)

        selected = path(action["path"])
        root, _ = self._parse()
        node = _node(root, selected)
        if op == "insert":
            kind, mode = action["kind"], action["mode"]
            if type(kind) is not str or kind not in DEFAULTS or type(mode) is not str:
                raise ValueError("Choose a selected panel type")
            return self.insert(selected, mode, kind, DEFAULTS[kind])
        if op == "attribute":
            key, value = action["key"], action["value"]
            if type(key) is not str or (value is not None and type(value) is not str):
                raise ValueError("Invalid parameter")
            name, _ = self.details(selected)
            params = allowed(name) if node["type"] == "panel" else {}
            if node["type"] == "panel":
                if key not in params or (value is not None and value not in params[key]):
                    raise ValueError("Parameter/value not selected")
                if value is None and key in DEFAULTS[name]:
                    raise ValueError("Required binding cannot be removed")
            return self.attribute(selected, key, value, {name: tuple(params)})
        if op == "remove":
            return self.remove(selected)
        if op == "reorder":
            if type(action["delta"]) is not int:
                raise ValueError("Invalid reorder direction")
            return self.reorder(selected, action["delta"])
        return self.move_panel(selected, path(action["target"]))

    def projection(self, selection=()):
        """Private editor projection; public #WEB only receives geometry."""
        nodes = []
        placements = []
        for path, kind, label in self.items():
            name, attrs = self.details(path)
            if kind == "panel":
                placements.append({"id": attrs["id"]})
            nodes.append({"path": list(path), "kind": kind, "label": label,
                          "name": name, "attrs": attrs,
                          "allowed": allowed(name) if kind == "panel" else {}})
        return {"raw": self.raw, "selection": list(selection), "nodes": nodes,
                "layout": project_web_layout(self.raw), "placements": placements,
                "palette": {name: dict(attrs) for name, attrs in DEFAULTS.items()}}

    def geometry(self, width, height, measures):
        _, specs, tree = parse_layout(self.raw)
        # Placeholder measures, never instantiate or execute target panels.
        class Preview:
            def __init__(self, info):
                self.info = info
            def measure(self, width):
                return self.info
        panels = [(identity, Preview(measures.get(kind, (1, True))))
                  for kind, identity, _ in specs]
        return plan_layout(tree, specs, panels, width, height)
