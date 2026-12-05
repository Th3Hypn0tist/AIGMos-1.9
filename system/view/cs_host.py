# deps: []
# libs: ["PANEL_LIB", "ERROR"]
# target: CP
"""Selected interactive CS View, with the original 1.8 greeting.

Only presentation and terminal input. BOOT remains the sole runtime owner.
"""
import curses
from collections import deque
from unicodedata import east_asian_width
from system.lib.panel.model import ViewFrame
from system.lib.contracts.errors import Error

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
    def __init__(self, execute, step, title):
        self.execute, self.step, self.title = execute, step, title
        self.lines = deque(maxlen=MAX_LINES)
        self.history = deque(maxlen=MAX_HISTORY)
        self.history_index = None
        self.draft = ""
        self.text = ""
        self.cursor = 0
        self.scroll = 0
        self.closed = False
        self.failed = False
        self.append("Ready | /help  /clear  /greeting  /exit | PgUp/PgDn scroll")

    def append(self, text):
        for line in str(text).split("\n"):
            self.lines.append("".join(c if c.isprintable() else " " for c in line)[:MAX_INPUT])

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
        outcome = self.execute(line)
        if outcome.is_failure():
            self.failed = True
            self.append(diagnostic(outcome.error))
        else:
            self.append(outcome.cso())

    def key(self, key, page=10):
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
        elif key == curses.KEY_LEFT:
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
            if len(candidate.encode("utf-8")) <= MAX_INPUT:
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
            lines = tuple(session.lines)
        elif self.kind == "label":
            lines = (session.title,)
        else:
            lines = (session.text,)
        return ViewFrame(self.kind, "", lines)


def compose_console(engine_type, registry_type, template, session):
    registry = registry_type()
    for kind, expected in (("monitor", {"target": "|"}),
                           ("label", {"input": "|:title"}),
                           ("cs", {"target": "|"})):
        def factory(attrs, kind=kind, expected=expected):
            binding = {key: value for key, value in attrs.items()
                       if key not in ("border", "align", "flow")}
            if binding != expected:
                raise ValueError("Unsupported console panel binding")
            return ConsolePanel(kind, session)
        registry.register(kind, factory)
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


def run_console(view, session):
    def run(screen):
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

        while not session.closed:
            session.tick()
            height, width = screen.getmaxyx()
            frames = view.frames()
            snapshot = (height, width, frames, session.cursor, session.scroll)
            if snapshot != previous:
                previous = snapshot
                screen.erase()
                cursor_position = None
                if height >= 2 and width >= 2:
                    by_id = dict(frames)
                    for identity, attrs, rect in view.layout(width, height):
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
                        kind = view.panel(identity).kind if identity is not None else "text"
                        if kind == "cs":
                            prompt = clip("CS> ", max(0, w-1))
                            draw(y+h-1, x, prompt, w, curses.A_BOLD)
                            text, cursor = session.viewport(max(1, w-cells(prompt)))
                            draw(y+h-1, x+cells(prompt), text, max(0, w-cells(prompt)))
                            cursor_position = (y+h-1, min(x+w-1, x+cells(prompt)+cursor))
                            continue
                        lines = by_id[identity].lines if identity is not None else (attrs["text"],)
                        if kind == "monitor":
                            end = max(0, len(lines) - session.scroll)
                            lines = lines[:end]
                        flow = attrs.get("flow", "bottom")
                        if flow == "top":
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
            try:
                key = screen.get_wch()
            except curses.error:
                continue
            session.key(key, max(1, height-4))
        return int(session.failed)

    try:
        return curses.wrapper(run)
    finally:
        view.close()
