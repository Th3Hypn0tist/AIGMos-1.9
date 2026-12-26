# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Initial selected local help. Not an AC-filtered help projection."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success

HELP = {
    "install": ("install <module> [site]", "Install selected module; site explicitly updates unmodified published templates."),
    "run": ("run <command|symbol>", "Execute existing CS or ordered symbolic routine."),
    "cp": ("cp <source> <target>", "Copy a selected STATE entry."),
    "get": ("get <address>", "Read a STATE entry."),
    "set": ("set <address> <JSON>", "Write a typed value. Literal assignment: $name:key = text."),
    "add": ("add <target> <value>", "Append one literal value to an & list or $/# numeric-key object."),
    "delete": ("delete <address>", "Delete a STATE entry."),
    "ls": ("ls [address|prefix*|>]", "List roots, immediate children, prefix matches or runtime inventory."),
    "cat": ("cat <address>", "Inspect an exact symbol through its owner."),
    "state.eq": ("state.eq <address> <JSON>", "Compare a STATE entry."),
    "run.start": ("run.start <runner>", "Request execution of a defined Runner."),
    "run.stop": ("run.stop <runner>", "Request stop of a defined Runner."),
    "run.flush": ("run.flush <runner>", "Flush queued requests."),
    "event.emit": ("event.emit <event>", "Emit a defined Event."),
    "import.code": ("import.code <source> <#target>", "Atomically import local UTF-8 files into STATE."),
    "site.tree": ("site.tree", "List selected templates and derived site navigation."),
    "site.preview": ("site.preview <path.tmpl> [draft]", "Validate and derive layout geometry without publishing."),
    "site.edit": ("site.edit <JSON>", "Return a private draft projection; optionally apply one typed edit. No write."),
    "site.open": ("site.open <path.tmpl> [draft]", "Open the selected private Studio projection."),
    "site.save": ("site.save <JSON>", "Validate a path/raw candidate and save $studio:draft."),
    "site.publish": ("site.publish <path.tmpl|JSON>", "Publish the saved draft or an exact path/raw candidate."),
    "test": ("test <all|group>", "Run selected native test fixtures; e.g. cs, state, input, ter, expose."),
    "help": ("help [command]", "List selected commands or show usage."),
    "/help": ("/help [command]", "Alias of local help."),
}


def register(registry, errors):
    def handle(raw, context):
        try:
            args = parse_arguments(raw, max_args=1)
        except ValueError:
            errors.fail("CS_ARGUMENT", "Invalid help arguments", "HELP", cs=context)
        selected = registry.names()
        if args:
            name = args[0]
            if name not in selected:
                errors.fail("HELP_UNKNOWN", "Command not selected", "HELP", cs=context)
            usage, description = HELP.get(name, (name, "No detailed help available."))
            return success(usage + "\n" + description)
        return success("\n".join(HELP.get(name, (name, "Selected command."))[0] + "  -  " +
                                 HELP.get(name, (name, "Selected command."))[1]
                                 for name in selected))

    registry.register_source("/system/library/commands/help.py", handle, effect="read")
    registry.register("/help", handle, effect="read")
