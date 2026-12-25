# deps: []
# libs: []
# target: CP
"""Selected console/Studio panel bindings shared by the hosts and authoring."""
CONSOLE_BINDINGS = {"monitor": {"target": "|"},
                    "label": {"input": "|:title"},
                    "cs": {"target": "|"}}
PANEL_STYLE = {"border": ("0", "1"), "align": ("left", "center", "right"),
               "flow": ("top", "middle", "bottom")}
PARTS = ("tree", "preview", "inspector", "status", "help")
DEFAULTS = {**CONSOLE_BINDINGS, "studio": {"part": "tree"}}


def allowed(name):
    if name not in DEFAULTS:
        return {}
    fields = {key: (value,) for key, value in DEFAULTS[name].items()}
    if name == "studio":
        fields["part"] = PARTS
    return {**fields, **PANEL_STYLE}
