# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Initial selected local help. Not an AC-filtered help projection."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success

HELP = {
    "install": ("install metamodule <identity> [site|composition] | install all", "Install declared MetaModule component closure; explicit migration only."),
    "run": ("run <command|symbol>", "Execute existing CS or ordered symbolic routine."),
    "cp": ("cp <source> <target> | cp --selected <request>", "Copy a STATE entry or publish a typed target/present/expected/value/receipt request."),
    "get": ("get <address> [--snapshot|--index N]", "Read a STATE entry, its presence/value snapshot or one & array element."),
    "set": ("set <address> [--index N] <JSON>", "Write a typed value or replace an existing & element. Literal assignment: $name:key = text."),
    "add": ("add <target> <value> | add &array --json <JSON>", "Append a literal or typed & value; numeric-key objects retain literal append."),
    "delete": ("delete <address> [--index N] | delete --selected <request>", "Delete a STATE entry, snapshot-checked selected target or & array element."),
    "ls": ("ls [address|prefix*|>] | ls --editor | ls <scope> --snapshot | ls %scope --receipts", "List roots, children, prefix matches, runtime inventory, named scope snapshots or admitted job status."),
    "cat": ("cat <address> [--index N]", "Inspect an exact symbol through its owner."),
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
