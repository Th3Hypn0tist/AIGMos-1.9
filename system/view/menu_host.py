# deps: []
# libs: ["PANEL_LIB"]
# target: CP
"""Selected synchronous terminal View binding for MenuPanel.

Use existing curses host and dialog adapter. Intended for pre-BOOT use.
"""
import curses
from system.lib.panel.curses_host import CursesViewHost
from system.lib.panel.dialog_curses import CursesDialogs


def menu_factory(panel_type, execute):
    def create(attrs):
        if set(attrs) != {"input"}:
            raise ValueError("MenuPanel requires input")
        panel = panel_type(attrs["input"], execute)
        panel.refresh()
        return panel
    return create


def run_menu(view, bind_dialogs, finished, start=None):
    """Host owns terminal only; no scheduler is running in this context."""
    if (not callable(bind_dialogs) or not callable(finished)
            or (start is not None and not callable(start))):
        raise ValueError("Invalid synchronous view binding")

    def run(window):
        panel = view.panel()
        if not all(callable(getattr(panel, name, None)) for name in
                   ("children", "back", "select", "frame")):
            raise ValueError("Menu host requires focused MenuPanel")
        host = CursesViewHost(view.title, lambda: panel.frame().lines, lambda: "")
        bind_dialogs(CursesDialogs(host, window))
        def browse():
            while not finished():
                children = panel.children()
                if not children:
                    panel.back()
                    children = panel.children()
                if not children:
                    raise ValueError("Empty menu")
                choice = host.choose(window, panel.frame().title,
                                     [item.shortcut + ". " + item.label for item in children])
                if choice is None:
                    if panel.frame().title == panel.root.split(":")[-1]:
                        return False
                    panel.back()
                    continue
                outcome = panel.select(children[choice].shortcut)
                if outcome is not None and outcome.is_failure():
                    host.choose(window, "Command failed", ["Back"])
            return True

        try:
            if start is None:
                return browse()
            while not finished():
                if not start():
                    return False
                if browse():
                    return True
            return True
        finally:
            bind_dialogs(None)
    try:
        return curses.wrapper(run)
    finally:
        view.close()
