# deps: []
# libs: []
# target: CP
"""Explicit terminal renderer binding for the reused Panel primitives."""
from .path_dialog import choose_directory
from .preview_dialog import choose_with_preview


class CursesDialogs:
    def __init__(self, host, window):
        self.host = host
        self.window = window

    def interact(self, kind, title, data):
        host, window = self.host, self.window
        if kind == "select":
            return host.choose(window, title, data["options"], data["selected"])
        if kind == "multiselect":
            return host.choose_many(window, title, data["options"],
                                    set(data["selected"]), include_all=data["include_all"],
                                    all_label=data["all_label"])
        if kind == "preview":
            return choose_with_preview(window, title, data["options"],
                                       lambda index: data["preview"][index],
                                       selected=data["selected"])
        if kind == "integer":
            return host.input_integer(window, title, default=data["default"],
                                      minimum=data["minimum"], maximum=data["maximum"])
        if kind == "text":
            return host.input_multiline(window, title, initial=data["initial"])
        if kind == "directory":
            return choose_directory(host, window, title, initial=data["initial"])
        raise ValueError("Unknown dialog renderer")

    def progress(self, title, lines, done, poll_ms, cancel):
        return self.host.progress_dialog(self.window, title, lines, done,
                                         poll_ms=poll_ms, cancel=cancel)
