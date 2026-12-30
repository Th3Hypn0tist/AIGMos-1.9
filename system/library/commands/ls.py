# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected ls command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success
from system.hc.cs.parser import parse_arguments, is_symbol_reference, scope_contains, editor_reference, generic_data_target, prompt_editor_target
from system.library.commands.get import read_snapshot


ROOT_HELP = ("$  key-value state", "#  structured address / namespace",
             "&  ordered list", "?  computed definitions", "%  runners runtime",
             "!  triggers runtime", "@  events runtime", "|  layout runtime", ">  expose runtime")


def bind(errors, state, expose, ter, routine_operations=None):
    def handle(raw, context):
        if not raw.strip():
            return success(list(ROOT_HELP))
        try:
            arguments = parse_arguments(raw, min_args=1, max_args=2)
        except ValueError:
            errors.fail("CS_ARGUMENT", "Invalid command arguments", "CS.BASIC")
        if not arguments[0]:
            errors.fail("CS_ARGUMENT", "Invalid command arguments", "CS.BASIC")
        address = arguments[0]
        if arguments == ["--editor"] or len(arguments) == 2 and arguments[1] == "--editor":
            # Named or root inventory, with exact scope and no bulk value reads.
            scopes = ("#", "$", "&") if len(arguments) == 1 else (address,)
            if any(not is_symbol_reference(scope, "$#&") for scope in scopes if scope not in ("#", "$", "&")):
                errors.fail("CS_ARGUMENT", "Invalid editor scope", "CS.BASIC")
            routine_scope = len(arguments) == 2 and (address == "&MM" or address.startswith("&MM."))
            if routine_scope and routine_operations is None:
                errors.fail("CS_UNAVAILABLE", "Routine owner unavailable", "CS.BASIC")
            protected = routine_operations() if routine_scope else ()
            refs = sorted({ref for root in scopes for ref in state.list_references(root)
                           if editor_reference(ref) and scope_contains(root, ref)
                           and (not routine_scope or ref.startswith("&MM."))})
            return success([{"name": ref, "read_only": (
                ref in protected or not is_symbol_reference(ref, "&") or len(ref) > 256
                if routine_scope else not (prompt_editor_target(ref) if address == "#P" else generic_data_target(ref)))} for ref in refs])
        if len(arguments) == 2:
            if arguments[1] == "--receipts":
                if ter is None or not is_symbol_reference(address, "%"):
                    errors.fail("CS_ARGUMENT", "Named runner scope required", "CS.BASIC")
                return success(ter.receipts(address))
            if arguments[1] == "--snapshot":
                # Named collection only. Enumerate via the ordinary selected
                # STATE facade, then apply the same scope boundary as REST
                # mutations; re-enter exact read authority for every value.
                if not is_symbol_reference(address, "$#&"):
                    errors.fail("CS_ARGUMENT", "Invalid snapshot scope", "CS.BASIC")
                rows = []
                for ref in state.list_references(address):
                    if scope_contains(address, ref):
                        row = read_snapshot(errors, state, ref)
                        row["target"] = ref
                        rows.append(row)
                return success(rows)
            if (arguments[1] != "--typed" or not address.startswith("#")
                    or "*" in address):
                errors.fail("CS_ARGUMENT", "Invalid typed navigation arguments", "CS.BASIC")
            return success(state.list_nodes(address))
        if address[0] in "!@%":
            if len(address) != 1 or ter is None:
                errors.fail("CS_ARGUMENT", "Runtime target not listable", "CS.BASIC")
            return success(ter.inventory(address))
        if "*" in address:
            if address.count("*") != 1 or not address.endswith("*") or len(address) == 1:
                errors.fail("CS_ARGUMENT", "Invalid prefix wildcard", "CS.BASIC")
            return success(state.list_references(address[:-1]))
        if address == ">":
            if expose is None:
                errors.fail("CS_UNAVAILABLE", "Expose unavailable", "CS.BASIC")
            return success(list(expose.inventory()))
        return success(state.list_entries(address))
    return handle
