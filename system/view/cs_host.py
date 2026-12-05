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
                           ("label", {"input": "|:title", "border": "1"}),
                           ("cs", {"target": "|"})):
        def factory(attrs, kind=kind, expected=expected):
            if attrs != expected:
                raise ValueError("Unsupported console panel attributes")
            return ConsolePanel(kind, session)
        registry.register(kind, factory)
    registry.seal()
    view = engine_type(registry).compose(template)
    try:
        if [view.panel(key).kind for key, _ in view.frames()] != ["monitor", "label", "cs"]:
            raise ValueError("Unsupported console panel composition")
        view.focus("cs")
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
                if height >= 5 and width >= 12:
                    body = height - 4
                    lines = frames[0][1].lines
                    end = max(0, len(lines) - session.scroll)
                    visible = lines[max(0, end - body):end]
                    for y, line in enumerate(visible, start=body-len(visible)):
                        draw(y, 0, line, width - 1)
                    draw(body, 0, "+" + "-" * (width-2) + "+", width)
                    label = clip(frames[1][1].lines[0], width-4)
                    x = max(1, (width - cells(label)) // 2)
                    draw(body+1, 0, "|", 1)
                    draw(body+1, x, label, width-x-1, curses.A_BOLD)
                    draw(body+1, width-1, "|", 1)
                    draw(body+2, 0, "+" + "-" * (width-2) + "+", width)
                    draw(height-1, 0, "CS> ", 4, curses.A_BOLD)
                    text, cursor = session.viewport(width-5)
                    draw(height-1, 4, text, width-5)
                    try:
                        curses.curs_set(1)
                        screen.move(height-1, min(width-1, cursor+4))
                    except curses.error:
                        pass
                else:
                    draw(0, 0, "Resize terminal", max(0, width-1))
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
