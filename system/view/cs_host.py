# deps: []
# libs: ["PANEL_LIB", "ERROR", "EXPOSE_PORTS"]
# target: CP
"""Selected interactive CS View, with the original 1.8 greeting.

Only presentation and terminal input. BOOT remains the sole runtime owner.
"""
import curses
from collections import deque
from unicodedata import east_asian_width
from system.lib.panel.model import ViewFrame
from system.lib.panel.catalog import CONSOLE_BINDINGS, PANEL_STYLE
from system.lib.contracts.errors import Error
from system.lib.expose_ports import local_ipv4, endpoint_urls, port_lines

GREETING = (
    "   #    ###  #####  #     #",
    "  # #    #  #     # ##   ##  ####   ####",
    " #   #   #  #       # # # # #    # #",
    "#     #  #  #  #### #  #  # #    #  ####",
    "#######  #  #     # #     # #    #      #",
    "#     #  #  #     # #     # #    # #    #",
    "#     # ###  #####  #     #  ####   ####",
    "",
    "      The HGI Command Surface",
)
MAX_LINES = 2048
MAX_HISTORY = 128
MAX_INPUT = 65536


def cells(text):
    return sum(2 if east_asian_width(c) in ("W", "F") else 1 for c in text)


def clip(text, width):
    used = 0
    out = []
    for c in text:
        size = cells(c)
        if used + size > width:
            break
        out.append(c)
        used += size
    return "".join(out)


def diagnostic(error):
    return "[error] " + error.record["code"] + ": " + error.record["message"]


class ConsoleSession:
    def __init__(self, execute, step, title, *, edit_expose_port=None):
        self.execute, self.step, self.title = execute, step, title
        self.edit_expose_port = edit_expose_port
        self.expose_port_edit = None
        self.expose_pending_ports = {}
        self.lines = deque(maxlen=MAX_LINES)
        self.history = deque(maxlen=MAX_HISTORY)
        self.history_index = None
        self.draft = ""
        self.text = ""
        self.cursor = 0
        self.scroll = 0
        self.closed = False
        self.failed = False
        self.expose_mode = False
        self.expose_rows = []
        self.expose_index = 0
        self.expose_visibility = {}
        self.expose_message = ""
        self.expose_ports = None
        self.expose_port_offset = 0
        self.site_request = None
        self.studio_request = None
        self.definition_request = None
        self.workspace_request = None
        self.site_title = None
        self.test_running = False
        self._test_lines = []
        self.redraw = None  # selected synchronous presentation callback
        self.append("Ready | /help  /expose  /site  /layout  /routine  /prompt  /tool  /mcp  /memory  /workbench  /cs  /clear  /greeting  /exit | PgUp/PgDn scroll")

    def append(self, text):
        for line in str(text).split("\n"):
            self.lines.append("".join(c if c.isprintable() else " " for c in line)[:MAX_INPUT])

    def test_progress(self, line):
        # Only the operator's current direct test command owns this buffer.
        # Other boot/runner/expose invocations keep their normal CS outcome.
        if self.test_running:
            self._test_lines.append(line)
            self.append(line)
            if self.redraw is not None:
                self.redraw()

    def tick(self):
        result = self.step()
        if isinstance(result, Error):
            self.failed = True
            self.append(diagnostic(result))

    def submit(self):
        line = self.text
        self.text, self.cursor, self.history_index, self.scroll = "", 0, None, 0
        if not line.strip():
            return
        if not self.history or self.history[-1] != line:
            self.history.append(line)
        # Exact local presentation controls, not protected STATE operations.
        if line.strip() == "/expose":
            self.expose_mode = True
            self.expose_visibility.clear()
            self.expose_message = ""
            self.expose_ports = None
            self.refresh_expose()
            return
        if line.strip().split()[0] in ("/routine", "/prompt", "/tool", "/mcp", "/memory"):
            parts = line.strip().split()
            if len(parts) != 2:
                self.append("Usage: /routine name | /prompt name | /tool name | /mcp provider:instance | /memory project:key")
            else:
                self.definition_request = (parts[0][1:], parts[1])
            return
        if line.strip().split()[0] == "/workbench":
            parts = line.strip().split()
            if len(parts) not in (4, 7):
                self.append("Usage: /workbench path.tmpl routine prompt [tool mcp project:key]")
            else:
                self.workspace_request = tuple(parts[1:])
            return
        if line.strip().split()[0] in ("/layout", "/studio"):
            args = line.strip().split()[1:] or ["index.tmpl"]
            if len(args) not in (1, 2) or (len(args) == 2 and args[1] != "draft"):
                self.append("Usage: /layout [path.tmpl [draft]]")
            else:
                self.studio_request = (args[0], len(args) == 2)
            return
        if line.strip() == "/site" or line.strip().startswith("/site "):
            args = line.strip().split()[1:] or ["index.tmpl"]
            if len(args) not in (1, 2) or (len(args) == 2 and args[1] != "draft"):
                self.append("Usage: /site [path.tmpl [draft]]")
            else:
                self.site_request = (args[0], len(args) == 2)
            return
        if line.strip() == "/cs":
            self.site_request = ()
            return
        if line.strip() == "/exit":
            self.closed = True
            return
        if line.strip() == "/clear":
            self.lines.clear()
            return
        if line.strip() == "/greeting":
            self.append("\n".join(GREETING))
            return
        self.append("CS> " + line)
        self.test_running = line.strip().split()[0] == "test"
        self._test_lines = []
        try:
            if self.test_running and self.redraw is not None:
                self.redraw()
            outcome = self.execute(line)
        finally:
            self.test_running = False
        emitted, self._test_lines = self._test_lines, []

        def append_remaining(report):
            lines = report.splitlines()
            if emitted and lines[:len(emitted)] == emitted:
                for remaining in lines[len(emitted):]:
                    self.append(remaining)
                return True
            return False

        if outcome.is_failure():
            self.failed = True
            error = outcome.error
            if (error.record["code"] == "TEST_FAILED"
                    and append_remaining(error.record["message"])):
                self.append("[error] TEST_FAILED: Native test group failed")
            else:
                self.append(diagnostic(error))
        else:
            result = outcome.cso()
            if not isinstance(result, str) or not append_remaining(result):
                self.append(result)

    def refresh_expose(self):
        outcome = self.execute("expose.status")
        if outcome.is_failure():
            self.expose_rows = []
            self.expose_message = diagnostic(outcome.error)
            return
        addresses = local_ipv4()
        self.expose_rows = [(row, endpoint_urls(row.get("endpoint"), addresses))
                            for row in outcome.value]
        self.expose_index = min(self.expose_index, max(0, len(self.expose_rows)-1))

    def expose_lines(self):
        if self.expose_ports is not None:
            return ("Ports | Up/Down/PgUp/PgDn scroll | F Refresh | P/Esc Back",
                    "OS socket inventory; successful bind is authoritative.",
                    *self.expose_ports[self.expose_port_offset:])
        if self.expose_port_edit is not None:
            identity, current = self.expose_port_edit
            return ("Expose | Edit port | Enter Save | Esc Cancel", "",
                    identity + "  Current configured port: " + str(current),
                    "New port: " + self.text,
                    "Port range: 1–65535. Restart AIGMos to apply.",
                    "", self.expose_message)
        lines = ["Expose | Up/Down select | S Start | X Stop | R Restart | E Edit port | V Visibility | K New password | P Ports | F Refresh | Esc Back", ""]
        if not self.expose_rows:
            lines.append("No registered Expose instances.")
        for i, (row, urls) in enumerate(self.expose_rows):
            ep = row.get("endpoint") or {}
            selected = ep
            mode = self.expose_visibility.get(row["identity"], ep.get("visibility", "local"))
            if row["status"] != "RUNNING" and "sharing_modes" in ep and mode != "local":
                selected = ep.get("sharing_endpoints", {}).get(mode)
                if selected is None:
                    selected = {"bind_ip": "0.0.0.0" if mode == "public" else "-",
                                "service": ep.get("service"), "port": ep.get("port")}
                    urls = ()
                else:
                    urls = endpoint_urls(selected, ())
            lines.append(("> " if i == self.expose_index else "  ") +
                         row["identity"] + "  " + str(selected.get("service", "-")) + "  " + row["status"] + "  " +
                         str(selected.get("bind_ip", "-")) + ":" + str(selected.get("port", "-")))
            if row["identity"] in self.expose_pending_ports:
                lines.append("    Saved port: " + str(self.expose_pending_ports[row["identity"]]) +
                             " (restart AIGMos to apply)")
            if "sharing_modes" in ep:
                available = mode == "local" or mode in ep["sharing_modes"]
                lines.append("    Visibility: " + mode.upper() + (" (TLS owner setup required)" if not available else ""))
                if mode == "lan" and selected.get("scheme") == "http":
                    lines.append("    Trusted LAN only (HTTP)")
                if mode == "public":
                    lines.append("    Public IPv4: " + selected.get("public_ip", "not configured"))
                if row["status"] == "RUNNING":
                    lines.append("    Active: " + ep.get("visibility", "local").upper())
            for url in urls:
                lines.append("    " + url + ("  (stopped)" if row["status"] != "RUNNING" else ""))
        if self.expose_message:
            lines.extend(("", self.expose_message))
        lines.extend(("", "Endpoint text: select/copy in your terminal."))
        return tuple(lines)

    def expose_key(self, key, page=10):
        if self.expose_port_edit is not None:
            if key == "\x1b":
                self.expose_port_edit = None
                self.text, self.cursor, self.expose_message = "", 0, ""
            elif key in ("\n", "\r", curses.KEY_ENTER):
                if not self.text or not 1 <= int(self.text) <= 65535:
                    self.expose_message = "Port must be 1–65535"
                    return
                identity, _ = self.expose_port_edit
                port = int(self.text)
                try:
                    self.edit_expose_port(identity, port)
                except ValueError as error:
                    self.expose_message = str(error)
                    return
                except (OSError, TypeError, KeyError):
                    self.expose_message = "Expose configuration could not be saved"
                    return
                current = (self.expose_rows[self.expose_index][0].get("endpoint") or {}).get("port")
                if port == current:
                    self.expose_pending_ports.pop(identity, None)
                    self.expose_message = "Port unchanged from active BOOT selection"
                else:
                    self.expose_pending_ports[identity] = port
                    self.expose_message = "Saved. Restart AIGMos to apply the selected port."
                self.expose_port_edit = None
                self.text, self.cursor = "", 0
            elif (isinstance(key, str) and key in "0123456789" and len(key) == 1) or key in (
                    curses.KEY_LEFT, curses.KEY_RIGHT, curses.KEY_HOME, curses.KEY_END,
                    curses.KEY_BACKSPACE, "\b", "\x7f", curses.KEY_DC):
                self.edit_text(key, limit=5)
            return
        if self.expose_ports is not None:
            if key in ("p", "P", "\x1b", "q", "Q"):
                self.expose_ports = None
                self.refresh_expose()
            elif key in ("f", "F"):
                self.expose_ports = tuple(port_lines())
                self.expose_port_offset = 0
            elif key in (curses.KEY_UP, curses.KEY_DOWN, curses.KEY_PPAGE, curses.KEY_NPAGE):
                delta = {curses.KEY_UP: -1, curses.KEY_DOWN: 1,
                         curses.KEY_PPAGE: -page, curses.KEY_NPAGE: page}[key]
                self.expose_port_offset = max(0, min(len(self.expose_ports)-1,
                                                    self.expose_port_offset+delta))
            return
        if key in ("p", "P"):
            self.expose_message = ""
            self.expose_ports = tuple(port_lines())
            self.expose_port_offset = 0
            return
        if key in ("\x1b", "q", "Q"):
            self.expose_mode = False
            self.expose_message = ""
            return
        if key == curses.KEY_UP:
            self.expose_message = ""
            self.expose_index = max(0, self.expose_index-1)
        elif key == curses.KEY_DOWN:
            self.expose_message = ""
            self.expose_index = min(max(0, len(self.expose_rows)-1), self.expose_index+1)
        elif key in ("f", "F"):
            self.expose_message = ""
            self.refresh_expose()
        elif isinstance(key, str) and key.lower() in ("s", "x", "r", "v", "k", "e") and self.expose_rows:
            row = self.expose_rows[self.expose_index][0]
            identity = row["identity"]
            ep = row.get("endpoint") or {}
            key = key.lower()
            if any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789>._:-" for c in identity):
                self.expose_message = "Unsupported Expose identity"
                return
            mode = self.expose_visibility.get(identity, ep.get("visibility", "local"))
            if key == "e":
                if not callable(self.edit_expose_port):
                    self.expose_message = "Port editing unavailable for this composition"
                elif row["status"] != "STOPPED":
                    self.expose_message = "Stop the instance before changing its port"
                elif type(ep.get("port")) is not int:
                    self.expose_message = "Selected instance has no editable port"
                else:
                    self.expose_port_edit = (identity, self.expose_pending_ports.get(identity, ep["port"]))
                    self.text, self.cursor, self.expose_message = "", 0, ""
                return
            if identity in self.expose_pending_ports and key in ("s", "r", "k"):
                self.expose_message = "Restart AIGMos before starting this changed endpoint"
                return
            if key == "v":
                self.expose_message = ""
                if "sharing_modes" not in ep:
                    self.expose_message = "Visibility selection unavailable for this binding"
                    return
                if row["status"] == "RUNNING":
                    self.expose_message = "Stop the instance before changing visibility"
                    return
                modes = ("local", "lan", "public")
                self.expose_visibility[identity] = modes[(modes.index(mode) + 1) % len(modes)]
                return
            if key == "k":
                if mode == "local":
                    self.expose_message = "Select LAN or PUBLIC first"
                    return
                # A new invitation revokes the old session by restarting the binding.
                key = "r" if row["status"] == "RUNNING" else "s"
            actions = {"s": ("start",), "x": ("stop",), "r": ("stop", "start")}[key]
            self.expose_message = ""
            for action in actions:
                command = "expose." + action + " " + identity
                if action == "start" and mode != "local":
                    command += " " + mode
                result = self.execute(command)
                if result.is_failure():
                    self.expose_message = diagnostic(result.error)
                    break
                if action == "start" and mode != "local" and result.payload_present:
                    self.expose_message = "One-time password (10 min): " + result.value["password"]
            else:
                if not self.expose_message:
                    self.expose_message = "OK"
            self.refresh_expose()

    def key(self, key, page=10):
        if self.expose_mode:
            self.expose_key(key, page)
            return
        if key in ("\n", "\r", curses.KEY_ENTER):
            self.submit()
        elif key == "\x04":
            self.closed = True
        elif key == curses.KEY_PPAGE:
            self.scroll = min(max(0, len(self.lines) - page), self.scroll + page)
        elif key == curses.KEY_NPAGE:
            self.scroll = max(0, self.scroll - page)
        elif key in (curses.KEY_UP, curses.KEY_DOWN):
            history = list(self.history)
            if not history:
                return
            if key == curses.KEY_UP:
                if self.history_index is None:
                    self.draft = self.text
                    self.history_index = len(history) - 1
                else:
                    self.history_index = max(0, self.history_index - 1)
            elif self.history_index is not None:
                self.history_index += 1
                if self.history_index >= len(history):
                    self.history_index = None
            self.text = self.draft if self.history_index is None else history[self.history_index]
            self.cursor = len(self.text)
        else:
            self.edit_text(key)

    def edit_text(self, key, limit=MAX_INPUT):
        if key == curses.KEY_LEFT:
            self.cursor = max(0, self.cursor - 1)
        elif key == curses.KEY_RIGHT:
            self.cursor = min(len(self.text), self.cursor + 1)
        elif key == curses.KEY_HOME:
            self.cursor = 0
        elif key == curses.KEY_END:
            self.cursor = len(self.text)
        elif key in (curses.KEY_BACKSPACE, "\b", "\x7f"):
            if self.cursor:
                self.text = self.text[:self.cursor-1] + self.text[self.cursor:]
                self.cursor -= 1
        elif key == curses.KEY_DC:
            self.text = self.text[:self.cursor] + self.text[self.cursor+1:]
        elif isinstance(key, str) and key.isprintable():
            candidate = self.text[:self.cursor] + key + self.text[self.cursor:]
            if len(candidate.encode("utf-8")) <= limit:
                self.text = candidate
                self.cursor += len(key)

    def viewport(self, width):
        width = max(1, width)
        start, used = self.cursor, 0
        while start > 0:
            size = cells(self.text[start-1])
            if used + size >= width:
                break
            used += size
            start -= 1
        return clip(self.text[start:], width), used


class ConsolePanel:
    def __init__(self, kind, session):
        self.kind, self.session = kind, session

    def measure(self, width):
        return (1, self.kind == "monitor")

    def frame(self):
        session = self.session
        if self.kind == "monitor":
            lines = session.expose_lines() if session.expose_mode else tuple(session.lines)
        elif self.kind == "label":
            title = ("Expose | " + session.title if session.expose_mode else
                     (session.site_title or session.title))
            lines = (title + (" | TEST RUNNING" if session.test_running else ""),)
        else:
            lines = (session.text,)
        return ViewFrame(self.kind, "", lines)




def register_console_panels(registry, session):
    for kind, expected in CONSOLE_BINDINGS.items():
        def factory(attrs, kind=kind, expected=expected):
            binding = {key: value for key, value in attrs.items()
                       if key not in ("border", "align", "flow")}
            if binding != expected:
                raise ValueError("Unsupported console panel binding")
            return ConsolePanel(kind, session)
        registry.register(kind, factory)


def compose_console(engine_type, registry_type, template, session):
    registry = registry_type()
    register_console_panels(registry, session)
    registry.seal()
    view = engine_type(registry).compose(template)
    try:
        editors = [key for key, _ in view.frames() if view.panel(key).kind == "cs"]
        if len(editors) != 1:
            raise ValueError("Console requires one command editor")
        view.focus(editors[0])
        return view
    except BaseException:
        view.close()
        raise


def splash(screen, tick):
    """Clear, display the legacy greeting, then wait for a key as in 1.8."""
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    previous = None
    while True:
        height, width = screen.getmaxyx()
        if previous != (height, width):
            previous = (height, width)
            screen.erase()
            screen.clearok(True)
            # ASCII art is one fixed-width block, not individually centered
            # lines. Preserve every leading space from the original greeting.
            art = GREETING[:-2]
            art_width = max(cells(line) for line in art)
            art_x = max(0, (width - art_width) // 2)
            lines = art + ("", GREETING[-1].strip(), "", "Press any key to continue")
            y = max(0, (height - len(lines)) // 2)
            for offset, line in enumerate(lines):
                if y + offset >= height:
                    break
                x = art_x if offset < len(art) else max(0, (width - cells(line)) // 2)
                available = max(0, width - x - 1)
                text = clip(line, available)
                try:
                    screen.addnstr(y+offset, x, text, available)
                except curses.error:
                    pass
            screen.refresh()
        tick()
        try:
            key = screen.get_wch()
        except curses.error:
            continue
        if key != curses.KEY_RESIZE:
            break
    screen.erase()
    screen.clearok(True)
    screen.refresh()


def run_console(view, session, load_site=None, load_studio=None, load_definition=None, load_workspace=None):
    active = view
    studio = None

    def run(screen):
        nonlocal active, studio
        screen.keypad(True)
        screen.timeout(10)
        splash(screen, session.tick)
        previous = None

        def draw(y, x, text, width, attr=0):
            if width <= 0:
                return
            try:
                screen.addnstr(y, x, clip(text, width), width, attr)
            except curses.error:
                pass

        def redraw():
            nonlocal previous
            height, width = screen.getmaxyx()
            frames = active.frames()
            snapshot = (height, width, frames, session.cursor, session.scroll)
            if snapshot != previous:
                previous = snapshot
                screen.erase()
                cursor_position = None
                if height >= 2 and width >= 2:
                    by_id = dict(frames)
                    for identity, attrs, rect in active.layout(width, height):
                        x, y, w, h = rect
                        border = attrs.get("border", "").lower() in ("1", "true", "yes", "on")
                        if border:
                            if w < 3 or h < 3:
                                continue
                            draw(y, x, "+" + "-" * (w-2) + "+", w)
                            draw(y+h-1, x, "+" + "-" * (w-2) + "+", w)
                            for dy in range(1, h-1):
                                draw(y+dy, x, "|", 1)
                                draw(y+dy, x+w-1, "|", 1)
                            x, y, w, h = x+1, y+1, w-2, h-2
                        kind = active.panel(identity).kind if identity is not None else "text"
                        if kind == "cs":
                            if session.expose_mode:
                                if session.expose_port_edit is not None:
                                    prompt = clip("Port> ", max(0, w-1))
                                    draw(y+h-1, x, prompt, w, curses.A_BOLD)
                                    text, cursor = session.viewport(max(1, w-cells(prompt)))
                                    draw(y+h-1, x+cells(prompt), text, max(0, w-cells(prompt)))
                                    cursor_position = (y+h-1, min(x+w-1, x+cells(prompt)+cursor))
                                else:
                                    draw(y+h-1, x, "Esc: return to CS", w)
                                continue
                            prompt = clip("CS> ", max(0, w-1))
                            draw(y+h-1, x, prompt, w, curses.A_BOLD)
                            text, cursor = session.viewport(max(1, w-cells(prompt)))
                            draw(y+h-1, x+cells(prompt), text, max(0, w-cells(prompt)))
                            cursor_position = (y+h-1, min(x+w-1, x+cells(prompt)+cursor))
                            continue
                        lines = by_id[identity].lines if identity is not None else (attrs["text"],)
                        if identity is not None:
                            fitted = getattr(active.panel(identity), "frame_for", None)
                            if callable(fitted):
                                lines = fitted(w, h).lines
                        if kind == "monitor" and not session.expose_mode:
                            end = max(0, len(lines) - session.scroll)
                            lines = lines[:end]
                        flow = "top" if kind == "monitor" and session.expose_mode else attrs.get("flow", "bottom")
                        if flow == "top":
                            if kind == "monitor" and session.expose_mode and h > 2:
                                selected = next((i for i, line in enumerate(lines) if line.startswith("> ")), 0)
                                begin = max(2, selected - (h-3)//2)
                                visible = lines[:2] + lines[begin:begin+h-2]
                            else:
                                visible = lines[:h]
                            offset = 0
                        elif flow == "middle":
                            begin = max(0, (len(lines)-h)//2)
                            visible = lines[begin:begin+h]
                            offset = max(0, (h-len(visible))//2)
                        else:
                            visible = lines[-h:]
                            offset = h-len(visible)
                        for dy, line in enumerate(visible, start=offset):
                            text = clip(line, w)
                            align = attrs.get("align", "left")
                            dx = (max(0, (w-cells(text))//2) if align == "center"
                                  else max(0, w-cells(text)) if align == "right" else 0)
                            draw(y+dy, x+dx, text, w-dx)
                try:
                    curses.curs_set(int(cursor_position is not None))
                    if cursor_position is not None:
                        screen.move(*cursor_position)
                except curses.error:
                    pass
                screen.refresh()
            return height

        # No worker thread, event-loop recursion or BOOT.step inside redraw.
        session.redraw = redraw

        while not session.closed:
            session.tick()
            if session.workspace_request is not None:
                request, session.workspace_request = session.workspace_request, None
                try:
                    if load_workspace is None:
                        raise ValueError("Workspace not selected")
                    replacement, controller = load_workspace(*request)
                except Error as error:
                    session.append(diagnostic(error))
                except ValueError as error:
                    session.append("[error] " + str(error))
                else:
                    if active is not view:
                        active.close()
                    active, studio = replacement, controller
                    previous = None
            if session.definition_request is not None:
                request, session.definition_request = session.definition_request, None
                try:
                    if load_definition is None:
                        raise ValueError("Definition editor not selected")
                    replacement, controller = load_definition(*request)
                except Error as error:
                    session.append(diagnostic(error))
                except ValueError as error:
                    session.append("[error] " + str(error))
                else:
                    if active is not view:
                        active.close()
                    active, studio = replacement, controller
                    previous = None
            if session.studio_request is not None:
                request, session.studio_request = session.studio_request, None
                try:
                    if load_studio is None:
                        raise ValueError("Studio not selected")
                    replacement, controller = load_studio(*request)
                except Error as error:
                    session.append(diagnostic(error))
                except ValueError as error:
                    session.append("[error] " + str(error))
                else:
                    if active is not view:
                        active.close()
                    active, studio = replacement, controller
                    previous = None
            if session.site_request is not None:
                request, session.site_request = session.site_request, None
                try:
                    if not request:
                        replacement = view
                    elif load_site is None:
                        raise ValueError("Site not selected")
                    else:
                        replacement = load_site(*request)
                except Error as error:
                    session.append(diagnostic(error))
                except ValueError:
                    session.append("[error] Site View unavailable or unsupported panel binding")
                else:
                    if active is not view:
                        active.close()
                    active = replacement
                    session.site_title = None if active is view else active.title
                    previous = None
            height = redraw()
            try:
                key = screen.get_wch()
            except curses.error:
                continue
            if studio is not None:
                if not studio.key(key):
                    active.close()
                    active, studio = view, None
                    session.site_title = None
                    previous = None
            else:
                session.key(key, max(1, height-4))
        return int(session.failed)

    try:
        return curses.wrapper(run)
    finally:
        session.redraw = None
        try:
            if active is not view:
                active.close()
        finally:
            view.close()
