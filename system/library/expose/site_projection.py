# deps: ["HC.CS"]
# libs: ["ERROR", "REST", "REST_HTTP", "SYMBOL_SYNTAX"]
# target: CP
"""One trusted local SITE projection using the existing WebEngine/REST transport.

Only approved panel capabilities leave the host; no browser-selected CS,
arbitrary addresses, role pins or provider configuration. Definition names
are restricted to the opted-in chat's own scopes. Model selection is limited
to the selected local chat and its installed provider inventory. No access
when AC is selected.
"""
import json
import hashlib
from system.hc.cs.outcome import PendingOutcome, success
from system.hc.cs.parser import is_hierarchical_name, snapshot_matches
from system.library.expose.definition_projection import routine_inventory, routine_name, routine_value, routine_document, tool_template, prompt_inventory, error_report
from system.lib.contracts.symbol_syntax import editor_reference, generic_data_target, scope_contains
from system.library.expose.rest import Rest
from system.library.expose.rest_http_cp import ShareableRESTBinding


class SiteProjection:
    def __init__(self, port, errors, execute, restricted, select, assets, chats, jobs, sharing=None, models=None,
                 model_profile=None, model_select=None, provider_specs=None, definitions_enabled=False,
                 queue_profiles=None, tool_commands=None, *, site_identity=None):
        self.errors, self.execute, self.restricted = errors, execute, restricted
        self.select, self.assets, self._chats, self.jobs = select, assets, chats, jobs
        self.site_identity = site_identity
        self.runtime_chats = callable(chats)
        self.routes = {}
        self.symbols = {}
        self.selectable_routes = set()
        self._cs_response = None
        self._cs_trace = None
        self.metrics = {}
        self.models = models
        self.model_profile, self.model_select = model_profile, model_select
        self.provider_specs = {name: dict(row) for name, row in (provider_specs or {}).items()}
        self.definitions_enabled = definitions_enabled is True
        self.queue_profiles = queue_profiles
        self.tool_commands = tool_commands
        self._discovery_response = None
        self.binding = ShareableRESTBinding(Rest("#", self.read, errors, self.write,
            self._responds, max_body_bytes=65536), port, self.project, sharing or {})

    @property
    def chats(self):
        return self._chats() if self.runtime_chats else self._chats

    def _chat_identity(self, attrs):
        if not self.runtime_chats:
            return attrs.get("alias")
        # Old SITE alias attributes select that site's stable instance, not
        # every instance using the same queue. Explicit instance overrides
        # are admitted only through the trusted local projection.
        if "instance" in attrs:
            return attrs["instance"]
        return self.site_identity

    def project(self):
        site, specs = self.select()
        routes, projectors, symbols, selectable = {}, {}, {}, set()
        for page, panels in specs.items():
            projectors[page] = {}
            for kind, panel, attrs in panels:
                def route_id():
                    if not self.runtime_chats and self.site_identity is None:
                        return str(len(routes))
                    identity = json.dumps([page, panel, kind, attrs, self.site_identity], sort_keys=True)
                    route = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
                    if "alias" in attrs:
                        selectable.add(route)
                    return route
                if kind in ("cs", "symbolviewer", "symboleditor"):
                    if self.binding.declared_endpoint().get("visibility") not in ("local", "lan"):
                        continue
                    target = route_id()
                    if kind == "cs" and not attrs:
                        alias = None
                    elif kind in ("symbolviewer", "symboleditor") and set(attrs) == {"symbol"}:
                        ref = attrs["symbol"]
                        if not ref.startswith(("#", "$", "&")) or any(c.isspace() for c in ref):
                            raise ValueError("Invalid selected symbol")
                        if ref in ("#", "$", "&"):
                            # Full namespace inventory is a trusted local capability.
                            if self.binding.declared_endpoint().get("visibility") != "local":
                                continue
                        elif kind == "symboleditor" and not self._symbol_writable_scope(ref):
                            raise ValueError("Unselected writable symbol scope")
                        if (ref == "#BOT:SM" and self.runtime_chats and not
                                any(row.get("root", "").startswith("#BOT.") for row in self.chats.values())):
                            continue
                        alias = None
                        symbols[target] = ref
                    elif kind != "symboleditor" and set(attrs) in ({"alias"}, {"instance"}) and self._chat_identity(attrs) in self.chats:
                        alias = self._chat_identity(attrs)
                        if kind == "symbolviewer":
                            symbols[target] = self.chats[alias]["history"]
                    else:
                        raise ValueError("Unselected SITE panel")
                    routes[target] = (alias, kind)
                    projectors[page][panel] = {"kind":kind,"route":target,
                        "role":self.chats[alias]["label"] if alias is not None else None,
                        "chat":alias is not None}
                    if kind == "symbolviewer" and alias is not None and self.runtime_chats:
                        projectors[page][panel]["live"] = True
                    if kind in ("symbolviewer", "symboleditor") and alias is None:
                        projectors[page][panel]["hierarchy"] = symbols[target].startswith("#")
                        projectors[page][panel]["array"] = symbols[target].startswith("&")
                        if kind == "symboleditor":
                            projectors[page][panel]["scope"] = symbols[target]
                    if kind == "cs" and alias is not None:
                        projectors[page][panel]["prompt_selector"] = bool(self.chats[alias].get("prompt_selection") or self.chats[alias].get("prompt_scope"))
                    continue
                if kind == "button":
                    if set(attrs) != {"label", "popup"} or not 1 <= len(attrs["label"]) <= 80:
                        raise ValueError("Invalid selected popup trigger")
                    destination, separator, panel_id = attrs["popup"].partition("#")
                    if (destination not in specs or separator and
                            not any(item[1] == panel_id and item[0] != "button" for item in specs[destination])
                            or not separator and destination == page):
                        raise ValueError("Unselected popup destination")
                    if self.binding.declared_endpoint().get("visibility") not in ("local", "lan"):
                        continue
                    target = route_id()
                    routes[target] = (None, kind)
                    projectors[page][panel] = {"kind":kind, "route":target, "label":attrs["label"],
                                               "popup":{"page":destination, "panel":panel_id if separator else None}}
                    continue
                if kind == "chat_export":
                    if set(attrs) not in ({"alias"}, {"instance"}) or self._chat_identity(attrs) not in self.chats:
                        raise ValueError("Invalid selected chat export")
                    if self.binding.declared_endpoint().get("visibility") not in ("local", "lan"):
                        continue
                    target = route_id()
                    routes[target] = (self._chat_identity(attrs), kind)
                    projectors[page][panel] = {"kind":kind, "route":target}
                    continue
                if kind not in ("chat", "chat_settings", "provider_alias", "tool_editor", "mcp_editor",
                                "prompt_editor", "context_meter", "chat_navigation", "routine_editor"):
                    continue
                if set(attrs) not in ({"alias"}, {"instance"}) or self._chat_identity(attrs) not in self.chats:
                    raise ValueError("Unselected SITE projector")
                alias = self._chat_identity(attrs)
                target = route_id()
                routes[target] = (alias, kind)
                if kind in ("context_meter", "chat_navigation", "prompt_editor", "routine_editor"):
                    if self.binding.declared_endpoint().get("visibility") not in ("local", "lan"):
                        continue
                    if kind == "prompt_editor" and not (self._bot_prompt(alias) or self.chats[alias].get("prompt_scope")):
                        continue
                    if kind == "routine_editor" and not self.definitions_enabled:
                        continue
                    projectors[page][panel] = {"kind":kind, "route":target,
                                               "role":self.chats[alias]["label"]}
                    if kind == "routine_editor":
                        projectors[page][panel]["routine_prefix"] = self._routine_prefix(alias)
                    continue
                if kind == "provider_alias":
                    if self.binding.declared_endpoint().get("visibility") not in ("local", "lan"):
                        continue
                    if not self.provider_specs:
                        raise ValueError("Unselected provider editor")
                    projectors[page][panel] = {"kind": kind, "route": target,
                                               "queue_aliases": callable(self.queue_profiles)}
                    continue
                if kind in ("tool_editor", "mcp_editor"):
                    mode = kind.split("_", 1)[0]
                    if self._definition_allowed(alias, mode):
                        projectors[page][panel] = {"kind": kind, "route": target,
                                                   "command_choices": mode == "tool" and callable(self.tool_commands)}
                    continue
                projectors[page][panel] = {"kind": kind, "role": self.chats[alias]["label"], "route": target,
                                           "definition_editors": [],
                                           "prompts": False,
                                           "model_selector": all(callable(fn) for fn in
                                               (self.models, self.model_profile, self.model_select)),
                                           "provider_editor": False,
                                           "stream_settings": self.runtime_chats and kind == "chat_settings"}
        # A trigger advertises only an explicitly declared, actually admitted
        # destination. Missing runtime capability never becomes a grant.
        for panels in projectors.values():
            for panel, spec in list(panels.items()):
                if spec["kind"] != "button":
                    continue
                popup = spec["popup"]
                targets = projectors[popup["page"]]
                if (popup["panel"] is not None and popup["panel"] not in targets
                        or popup["panel"] is None and not any(row["kind"] != "button" for row in targets.values())):
                    del panels[panel]
        admitted = {spec["route"] for panels in projectors.values() for spec in panels.values()}
        routes = {route: value for route, value in routes.items() if route in admitted}
        if self.runtime_chats and self.binding.declared_endpoint().get("visibility") in ("local", "lan"):
            for panels in projectors.values():
                for spec in panels.values():
                    if routes[spec["route"]][0] is not None and spec["route"] in selectable:
                        spec["instance_selection"] = True
        self.routes = routes
        self.symbols = {route: value for route, value in symbols.items() if route in admitted}
        self.selectable_routes = selectable.intersection(admitted)
        return self.assets(site, projectors, diagnostics=self.binding.declared_endpoint().get("visibility") in ("local", "lan"))

    def _select(self, address, prefix, operations):
        if address.startswith(prefix):
            parts = address[len(prefix):].split(":")
            route, separator, requested = parts[0].partition(".")
            if len(parts) == 2 and route in self.routes and parts[1] in operations:
                alias, kind = self.routes[route]
                if (self.symbols.get(route) in ("#", "$", "&")
                        and self.binding.declared_endpoint().get("visibility") != "local"):
                    self.errors.fail("EXP_MISSING", "Unselected local symbol inventory", "WEBENGINE")
                if separator:
                    if (not self.runtime_chats or route not in self.selectable_routes or alias is None or requested not in self.chats
                            or self.binding.declared_endpoint().get("visibility") not in ("local", "lan")):
                        self.errors.fail("EXP_MISSING", "Unselected chat instance", "WEBENGINE")
                    alias = requested
                if alias is not None and (alias not in self.chats or
                        self.runtime_chats and self.binding.declared_endpoint().get("visibility") not in ("local", "lan")):
                    self.errors.fail("EXP_MISSING", "Unselected chat instance", "WEBENGINE")
                if kind == "cs" and self.binding.declared_endpoint().get("visibility") in ("local", "lan"):
                    operation = parts[1]
                    if operation == "execute" or (operation == "routine_trace" and prefix == "?REST:panel:"):
                        return alias, operation
                    if alias is not None:
                        if (prefix == "#REST:panel:" and operation == "send" or
                                prefix == "?REST:panel:" and operation == "status"):
                            return alias, operation
                        if (self._bot_prompt(alias) or self.chats[alias].get("prompt_scope")) and (
                                prefix == "?REST:panel:" and operation == "prompts" or
                                prefix == "#REST:panel:" and operation == "prompt_bind"):
                            return alias, operation
                if kind == "symbolviewer" and prefix == "?REST:panel:" and self.binding.declared_endpoint().get("visibility") in ("local", "lan"):
                    if parts[1] == "symbol" or parts[1] == "live" and self.runtime_chats and alias is not None:
                        return alias, parts[1]
                    if alias is None and (parts[1] == "list" or parts[1].startswith("item-")):
                        return alias, parts[1]
                local = self.binding.declared_endpoint().get("visibility") in ("local", "lan")
                operation = parts[1]
                collection_read = prefix == "?REST:panel:" and (operation == "list" or operation.startswith("item-"))
                if local and kind == "symboleditor" and alias is None and (
                        collection_read
                        or prefix == "#REST:panel:" and operation in ("save", "delete")):
                    return alias, operation
                if (local and kind == "provider_alias" and prefix == "?REST:panel:"
                        and callable(self.queue_profiles)
                        and (operation == "queue_aliases" or operation.startswith("alias-models-"))):
                    return alias, operation
                if local and kind == "chat_export" and prefix == "?REST:panel:" and operation == "history":
                    return alias, operation
                if kind == "chat_settings" and operation in ("status", "context", "model"):
                    return alias, operation
                if local and kind == "chat_settings" and operation == "providers":
                    return alias, operation
                if local and kind == "chat_settings" and operation == "model_select":
                    return alias, operation
                if local and self.runtime_chats and kind == "chat_settings" and operation in ("stream_settings", "routine_selection"):
                    return alias, operation
                if local and self.runtime_chats and kind == "chat_settings" and (
                        prefix == "?REST:panel:" and operation == "roles"
                        or prefix == "#REST:panel:" and operation == "role_select"):
                    return alias, operation
                if local and kind == "chat_settings" and operation.startswith(("models-", "catalog-")):
                    return alias, operation
                if local and kind == "context_meter" and prefix == "?REST:panel:" and operation in ("status", "context"):
                    return alias, operation
                if local and kind == "chat_navigation" and (
                        prefix == "?REST:panel:" and operation == "chats"
                        or self.runtime_chats and prefix == "#REST:panel:" and operation == "delete"):
                    return alias, operation
                if local and kind == "prompt_editor" and (
                        collection_read
                        or prefix == "#REST:panel:" and operation in ("save", "delete", "prompt_bind", "prompt_collection")):
                    return alias, operation
                if local and kind == "routine_editor" and self.definitions_enabled and (
                        collection_read
                        or prefix == "#REST:panel:" and operation in ("save", "delete")):
                    return alias, operation
                if (kind == "chat" and (local or operation in ("history", "status", "context", "model", "send")) and operation not in ("execute", "symbol")) or (local and kind == "provider_alias" and prefix == "?REST:panel:" and parts[1] == "providers"):
                    return alias, parts[1]
                if local and kind in ("tool_editor", "mcp_editor"):
                    mode = kind.split("_", 1)[0]
                    if (self._definition_allowed(alias, mode)
                            and (prefix == "#REST:panel:" and (operation in ("save", "delete")
                                    or mode == "mcp" and operation == "mcp_discover")
                                 or collection_read
                                 or prefix == "?REST:panel:" and operation == (
                                     "mcp_discover" if mode == "mcp" else "tool_commands"))):
                        return alias, parts[1]
        self.errors.fail("EXP_MISSING", "Unselected SITE panel route", "WEBENGINE")

    def _responds(self, address):
        if address.endswith(":execute"):
            self._select(address, "?REST:panel:", ("execute",))
            return True
        if not address.endswith(":mcp_discover"):
            return False
        alias, _ = self._select(address, "?REST:panel:", ("mcp_discover",))
        return self._definition_allowed(alias, "mcp")

    def _status(self, alias):
        job = self.jobs.get(alias)
        if job is None:
            return "ready"
        result = job.poll()
        if result is None:
            return "pending"
        if result.is_failure():
            record = result.error.record
            return "error: " + record["code"] + (": " + record["message"] if self.runtime_chats else "")
        self.metrics[alias] = result.value.get("context")
        return "complete"

    def _bot_prompt(self, alias):
        return (self.chats[alias].get("prompt_selection") or "").startswith("#BOT.")

    def _prompt_writable(self, alias, ref):
        # Prompt libraries keep their existing owner; other selected text
        # collections use exactly the generic writable symbol boundary.
        head = ref.casefold()
        if head == "#p:system" or head.startswith("#p:system:"):
            return False
        if ref.startswith("#P:"):
            return True
        collection = self.chats[alias].get("prompt_collection")
        return (collection is not None and self._symbol_writable_scope(collection)
                and self._symbol_writable_ref(ref))

    def _prompt_ref(self, alias, name, mutable=False):
        if self._bot_prompt(alias):
            from system.lib.contracts.symbol_syntax import system_prompt_reference
            try:
                ref = system_prompt_reference(name, self.chats[alias].get("prompt_collection"))
                if not ref:
                    raise ValueError("Empty prompt reference")
            except ValueError:
                self.errors.fail("PROMPT_NAME", "Select an exact prompt symbol in the admitted collection", "WEBENGINE")
        else:
            scope = self.chats[alias].get("prompt_scope")
            if name == "#P:system:development" and not mutable:
                return name
            if (not scope or type(name) is not str or not name.startswith(scope + ":")
                    or not is_hierarchical_name(name[len(scope) + 1:])):
                self.errors.fail("PROMPT_NAME", "Select an exact prompt symbol in the owned collection", "WEBENGINE")
            ref = name
        if mutable and not self._prompt_writable(alias, ref):
            self.errors.fail("PROMPT_READ_ONLY", "Selected prompt is read-only or has a separate owner", "WEBENGINE")
        return ref

    def _prompt_names(self, alias):
        if self._bot_prompt(alias):
            return prompt_inventory(self.restricted, self.chats[alias].get("prompt_collection"))
        scope = self.chats[alias]["prompt_scope"]
        prefix = scope + ":"
        return [ref for ref in self.restricted("ls " + scope + "*").require_success().value
                if type(ref) is str and ref.startswith(prefix)
                and is_hierarchical_name(ref[len(prefix):])]

    def _prompt_roots(self, alias):
        if self._bot_prompt(alias):
            from system.lib.contracts.symbol_syntax import system_prompt_roots
            return system_prompt_roots(self.chats[alias].get("prompt_collection"))
        return (self.chats[alias]["prompt_scope"],)

    def _definition_allowed(self, alias, mode):
        return (self.definitions_enabled and mode in ("tool", "mcp")
                and self.binding.declared_endpoint().get("visibility") in ("local", "lan")
                and bool(self.chats[alias].get(mode + "_scope")))

    @staticmethod
    def _definition_name(mode, name):
        return is_hierarchical_name(name) and (mode == "tool" or ":" not in name)

    def _definition_ref(self, alias, mode, name):
        if not self._definition_allowed(alias, mode) or not self._definition_name(mode, name):
            raise ValueError("Unselected owned definition")
        return self.chats[alias][mode + "_scope"] + ":" + name

    def _definition_names(self, alias, mode):
        if not self._definition_allowed(alias, mode):
            raise ValueError("Unselected definition editor")
        scope = self.chats[alias][mode + "_scope"]
        # Canonical STATE leaf enumeration, not a physical directory walk.
        # Filter exact namespace boundary: a similarly named sibling is not owned.
        refs = self.restricted("ls " + scope + "*").require_success().value
        if type(refs) not in (list, tuple):
            raise ValueError("Invalid definition inventory")
        prefix = scope + ":"
        return [ref[len(prefix):] for ref in refs
                if type(ref) is str and ref.startswith(prefix)
                and self._definition_name(mode, ref[len(prefix):])]

    def _definition_read(self, alias, mode, name):
        ref = self._definition_ref(alias, mode, name)
        outcome = self.restricted("cat " + ref)
        if not outcome.is_failure() or outcome.error.record["code"] != "STATE_MISSING":
            return outcome
        if mode == "mcp":
            return success({"endpoint": "http://127.0.0.1:9999/mcp", "tools": []})
        if self.runtime_chats:
            return success(tool_template(ref, "#BOT:SM", listing=True))
        return success(tool_template(ref, self.chats[alias]["input"]))

    def _discover(self, alias, name):
        if not self.runtime_chats and self._status(alias) == "pending":
            raise ValueError("Chat turn pending")
        ref = self._definition_ref(alias, "mcp", name)
        self._discovery_response = None
        result = self.execute("mcp.discover " + ref).require_success()
        self._discovery_response = (alias, result.value)
        return success()

    def _role_inventory(self, alias):
        # The existing selected ROLE library and BOT publication own this
        # capability. Do not copy role definitions or grant any tool here.
        active = self.chats[alias]["role"]
        refs = self.restricted("ls #ROLE*").require_success().value
        if type(refs) is not list:
            raise ValueError("Invalid selected role inventory")
        rows = []
        for ref in sorted(set(ref for ref in refs if type(ref) is str
                              and ref.startswith("#ROLE:") and is_hierarchical_name(ref[6:]))):
            role = self.restricted("get " + ref).require_success().value
            if (type(role) is dict and type(role.get("system_prompt")) is str
                    and "output_schema" not in role):
                rows.append({"name": ref, "tool_grants": role.get("tool_grants", [])})
        return {"active": active, "roles": rows}

    def _model_catalog(self, provider):
        if not callable(self.models):
            raise ValueError("Unselected model inventory")
        if self.provider_specs:
            if provider not in self.provider_specs:
                raise ValueError("Unselected provider alias")
            rows = self.models(provider)
        else:
            rows = self.models()
        # Old adapter fixtures may return name/digest pairs without metadata.
        # Only allowlisted display fields cross the selected SITE boundary.
        catalog = {}
        for name, digest in rows:
            raw = rows.get((name, digest), {}) if type(rows) is dict else {}
            row = {"name": name}
            for key in ("parameter_size", "quantization", "family"):
                value = raw.get(key)
                if type(value) is str and value:
                    row[key] = value
            size = raw.get("size_bytes")
            if type(size) is int and size >= 0:
                row["size_bytes"] = size
            catalog[name] = row
        return [catalog[name] for name in sorted(catalog)]

    def _models(self, provider):
        return [row["name"] for row in self._model_catalog(provider)]

    @staticmethod
    def _routine_prefix(alias):
        if (type(alias) is not str or not 1 <= len(alias) <= 64
                or any(not c.isascii() or not (c.isalnum() or c == "_") for c in alias)):
            return ""
        return "&MM." + alias + "."

    def _routine_inventory(self, alias):
        prefix = self._routine_prefix(alias)
        active = self.chats[alias].get("routine")
        return {ref: readonly or not (prefix and ref.startswith(prefix))
                for ref, readonly in routine_inventory(self.restricted).items()
                if (prefix and ref.startswith(prefix)) or ref == active}

    @staticmethod
    def _routine_name(name):
        return routine_name(name)

    def _routine_read(self, alias, name):
        inventory = self._routine_inventory(alias)
        if name is None:
            return success([{"name": ref, "read_only": readonly}
                            for ref, readonly in sorted(inventory.items())])
        if name not in inventory:
            raise ValueError("Unselected routine")
        return success(routine_document(self.restricted, name,
                       allowed=lambda target: target in inventory))

    def _routine_target(self, alias, name, deleting):
        inventory = self._routine_inventory(alias)
        if type(name) is not str:
            raise ValueError("Invalid routine name")
        if name in inventory:
            if inventory[name]:
                raise ValueError("Routine belongs to another or read-only entity")
            return name
        if (not deleting and self._routine_prefix(alias) and name.startswith(self._routine_prefix(alias))
                and len(name) <= 129 and "-" not in name
                and self._routine_name(name[1:])):
            return name
        raise ValueError("Routine requires the selected entity prefix")

    _symbol_name = staticmethod(editor_reference)
    _symbol_writable_scope = staticmethod(generic_data_target)
    _symbol_writable_ref = staticmethod(generic_data_target)

    def _symbol_target(self, route, deleting, value):
        root = self.symbols[route]
        if type(value["present"]) is not bool:
            raise ValueError("Invalid selected symbol mutation")
        ref = value["name"]
        namespace = root in ("#", "$", "&")
        if (not (namespace or self._symbol_writable_scope(root)) or not self._symbol_writable_ref(ref)
                or not scope_contains(root, ref)
                or (root.startswith("&") and not namespace and ref != root)):
            raise ValueError("Unselected writable symbol")
        existing = self.restricted("get " + ref)
        if existing.is_failure():
            if existing.error.record["code"] != "STATE_MISSING":
                existing.require_success()
            if deleting or not snapshot_matches(value["present"], value["expected"], False, None):
                raise ValueError("Selected symbol changed")
        elif not snapshot_matches(value["present"], value["expected"], True, existing.value):
            raise ValueError("Selected symbol changed")
        if not deleting and ref.startswith("&") and type(value["value"]) is not list:
            raise ValueError("Ordered array required")
        return ref

    def _symbol_items(self, root):
        # The selected template fixes the scope. Enumerate only through the
        # existing restricted CS ingress; never expose physical adapter keys.
        refs = self.restricted("ls " + root + "*").require_success().value
        if type(refs) is not list:
            raise ValueError("Invalid selected symbol inventory")
        result = []
        for ref in refs:
            if scope_contains(root, ref):
                result.append(ref)
        return result

    def _prompt_list(self, alias):
        chat = self.chats[alias]
        if not chat.get("prompt_scope") and not self._bot_prompt(alias):
            raise ValueError("Unselected prompt editor")
        selection = self.restricted("get " + chat["prompt_selection"])
        active = ("" if self._bot_prompt(alias) and selection.is_failure()
                  and selection.error.record["code"] == "STATE_MISSING"
                  else selection.require_success().value)
        names = self._prompt_names(alias)
        if not self._bot_prompt(alias):
            system = self.restricted("get #P:system:development")
            if not system.is_failure():
                names.insert(0, "#P:system:development")
        roots = self._prompt_roots(alias)
        collection = chat.get("prompt_collection")
        default = collection or ("#P:bot:systemp" if self._bot_prompt(alias) else roots[0])
        capabilities = [chat[mode + "_scope"] for mode in ("mcp", "tool")
                        if self._definition_allowed(alias, mode)]
        return success({"names": names, "active": active if active in names else "",
                        "capability_scopes": capabilities,
                        "collection": collection, "roots": list(roots),
                        "write_root": default if self._prompt_writable(alias, default + ":entry") else None,
                        "writable_roots": [root for root in roots if self._prompt_writable(alias, root + ":entry")],
                        "read_only": [name for name in names if not self._prompt_writable(alias, name)]})

    def _symbol_read(self, alias, name, route):
        root = self.symbols[route]
        items = self._symbol_items(root)
        editor = self.routes[route][1] == "symboleditor"
        if editor and root.startswith("&") and root != "&":
            items = [ref for ref in items if ref == root]
        if name is None:
            if editor:
                return success([{"name": ref, "read_only": not self._symbol_writable_ref(ref)} for ref in items])
            return success(items)
        if name not in items:
            raise ValueError("Unselected symbol")
        return self.restricted("cat " + name)

    def _collection_read(self, address, alias, operation):
        """One selected collection read; the caller owns the projection."""
        route = address.split(":")[-2].partition(".")[0]
        _, kind = self.routes[route]
        name = None
        if operation != "list":
            key = operation[len("item-"):]
            if not key or len(key) > 1024:
                raise ValueError("Invalid item selection")
            name = bytes.fromhex(key).decode("ascii")
            if name.encode("ascii").hex() != key:
                raise ValueError("Noncanonical item selection")
        handler = {
            "symbolviewer": self._symbol_read,
            "symboleditor": self._symbol_read,
            "routine_editor": lambda alias, name, route: self._routine_read(alias, name),
            "prompt_editor": lambda alias, name, route: self._prompt_list(alias) if name is None else
                self.restricted("cat " + self._prompt_ref(alias, name)),
            "tool_editor": self._object_read,
            "mcp_editor": self._object_read,
        }.get(kind)
        if handler is None:
            raise ValueError("Unselected collection operation")
        return handler(alias, name, route)

    def _object_read(self, alias, name, route):
        mode = self.routes[route][1].split("_", 1)[0]
        return (success(self._definition_names(alias, mode)) if name is None
                else self._definition_read(alias, mode, name))

    def read(self, address):
        if address == "?REST:diagnostics:errors":
            if self.binding.declared_endpoint().get("visibility") not in ("local", "lan"):
                self.errors.fail("EXP_MISSING", "Unselected diagnostic projection", "WEBENGINE")
            return error_report(self.errors)
        operation = address.rsplit(":", 1)[-1]
        if operation == "list" or operation.startswith("item-"):
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            return self._collection_read(address, alias, operation)
        if operation == "chats":
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            if self.runtime_chats:
                return success([{"id": identity, "label": identity, "active": identity == alias,
                                 "deletable": identity != self.site_identity}
                                for identity in sorted(self.chats)])
            return success([{"label": self.chats[alias]["label"], "active": True}])
        if operation == "roles":
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            return success(self._role_inventory(alias))
        if operation == "routine_selection":
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            return success({"active": self.chats[alias].get("routine", ""),
                            "routines": sorted(self._routine_inventory(alias))})
        if operation == "stream_settings":
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            return success(self.chats[alias]["stream_view"])
        if operation == "live":
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            policy = self.chats[alias]["stream_view"]
            frame = {"streams": [], "pending_prompt": None, "stream_view": policy, "omitted": 0}
            receipt = self.jobs.get(alias)
            if receipt is None:
                return success(frame)
            outcome = receipt.poll()
            if outcome is not None and not outcome.is_failure():
                # Completed Q already published the sole chat JSON record.
                return success(frame)
            if outcome is None:
                frame["pending_prompt"] = getattr(receipt, "chat_prompt", None)
                child = receipt.active_pending() if callable(getattr(receipt, "active_pending", None)) else receipt
                if child is not None and child.poll() is not None and getattr(child, "chat_prompt", None) is not None:
                    frame["pending_prompt"] = None
                    if not child.poll().is_failure():
                        return success(frame)
            group = getattr(receipt, "routine_streams", {"items": [receipt], "omitted": 0})
            frame["omitted"] = group["omitted"]
            for pending in group["items"]:
                kind = getattr(pending, "stream_kind", None)
                if kind not in ("q", "qc") or (kind == "qc" and policy["qc"] == "hidden"):
                    continue
                number = pending.value["request_id"]
                done = pending.poll() is not None
                if done:
                    live = getattr(pending, "stream_frame", None)
                    status = getattr(pending, "stream_status", "complete")
                elif kind == "qc" and policy["qc"] == "after":
                    continue
                else:
                    snapshot = self.restricted("q.live " + str(number)).require_success().value
                    live, status = snapshot["live"], snapshot["status"]
                if live is None:
                    continue
                thinking, response = live["thinking"], live["response"]
                tools = live.get("tools", [])
                if kind == "q":
                    if policy["thinking"] == "hidden" or (policy["thinking"] == "after" and not done):
                        thinking = ""
                    # Completed Q response belongs exclusively to canonical history.
                    if done or policy["response"] == "after":
                        response = ""
                if thinking or response or tools:
                    frame["streams"].append({"request_id": number, "kind": kind, "command": pending.stream_command,
                                             "status": status, "done": done, "thinking": thinking, "response": response,
                                             "tools": tools})
            return success(frame)
        if operation == "symbol":
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            ref = self.chats[alias]["history"] if alias is not None else self.symbols[address.split(":")[-2]]
            return self.restricted("cat " + ref)
        if operation == "routine_trace":
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            selected = self._cs_trace
            outcome = selected[1] if selected is not None and selected[0] == address else self.jobs.get(alias)
            if outcome is None or not hasattr(outcome, "routine_trace"):
                return success({"commands": [], "pending": False})
            pending = isinstance(outcome, PendingOutcome) and outcome.poll() is None
            return success({"commands": list(outcome.routine_trace), "pending": pending})
        if operation == "execute":
            self._select(address, "?REST:panel:", (operation,))
            response, self._cs_response = self._cs_response, None
            if response is None or response[0] != address:
                self.errors.fail("EXP_MISSING", "No current CS response", "WEBENGINE")
            return success(response[1])
        if operation == "mcp_discover":
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            payload, self._discovery_response = self._discovery_response, None
            if (not self._definition_allowed(alias, "mcp") or payload is None or payload[0] != alias):
                self.errors.fail("EXP_MISSING", "No current discovery response", "WEBENGINE")
            return success(payload[1])
        if operation == "tool_commands":
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            if not self._definition_allowed(alias, "tool") or not callable(self.tool_commands):
                raise ValueError("Unselected tool command inventory")
            return success(self.tool_commands())
        if operation == "queue_aliases":
            self._select(address, "?REST:panel:", (operation,))
            profiles = self.queue_profiles()
            return success([{"alias": name, **{key: row[key] for key in
                            ("provider", "model", "num_ctx", "max_tokens")}}
                            for name, row in sorted(profiles.items())])
        if operation.startswith("alias-models-"):
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            if not self.runtime_chats and self._status(alias) == "pending":
                raise ValueError("Chat busy")
            provider = operation[len("alias-models-"):]
            if provider not in self.provider_specs:
                raise ValueError("Unselected provider alias")
            return success(self._models(provider))
        if operation.startswith(("models-", "catalog-")):
            alias, _ = self._select(address, "?REST:panel:", (operation,))
            if not self.runtime_chats and self._status(alias) == "pending":
                raise ValueError("Chat busy")
            provider = operation.split("-", 1)[1]
            if not self.provider_specs or provider not in self.provider_specs:
                raise ValueError("Unselected provider alias")
            return success(self._model_catalog(provider) if operation.startswith("catalog-") else self._models(provider))
        alias, operation = self._select(address, "?REST:panel:", ("history", "status", "context", "prompts", "model", "providers"))
        if operation == "providers":
            if not self.provider_specs:
                raise ValueError("Unselected provider editor")
            return success([dict(row, alias=name) for name, row in sorted(self.provider_specs.items())])
        if operation == "model":
            if not all(callable(fn) for fn in (self.models, self.model_profile, self.model_select)):
                raise ValueError("Unselected model selector")
            if not self.runtime_chats and self._status(alias) == "pending":
                raise ValueError("Chat busy")
            profile = self.model_profile(alias)
            try:
                catalog = self._model_catalog(profile["provider"])
                available = True
            except Exception:
                catalog, available = [], False
            return success({"provider": profile["provider"], "model": profile["model"],
                            "models": [row["name"] for row in catalog], "catalog": catalog,
                            "providers": sorted(self.provider_specs) or [profile["provider"]],
                            "inventory_available": available,
                            "capacity": profile["num_ctx"], "max_tokens": profile["max_tokens"],
                            "sampling": {key: profile.get(key) for key in ("temperature", "top_p")},
                            "presence_penalty": profile.get("presence_penalty", 0),
                            "stream": profile.get("stream", False), "think": profile.get("think", False),
                            "view_thinking": profile.get("view_thinking", False)})
        if operation == "prompts":
            return self._prompt_list(alias)
        if operation == "status":
            return success(self._status(alias))
        if operation == "context":
            state = self._status(alias)
            metrics = self.metrics.get(alias)
            profile = self.model_profile(alias) if callable(self.model_profile) else {}
            if metrics is not None and profile and any(
                    metrics.get(key) != profile.get(key) for key in ("provider", "model", "digest", "max_tokens")):
                metrics = None
            if metrics is not None and profile and metrics.get("capacity") != profile["num_ctx"]:
                metrics = None
            return success({"measurement": metrics, "stale": state != "complete" or metrics is None,
                            "model": profile.get("model", self.chats[alias].get("model")),
                            "capacity": profile.get("num_ctx", self.chats[alias].get("capacity"))})
        return self.restricted("get " + self.chats[alias]["history"])

    def _submit_cs(self, alias, value, *, chat_only=False):
        if type(value) is not str or not value.strip() or len(value.encode("utf-8")) > 16384:
            raise ValueError("Invalid CS input")
        line = value.strip()
        raw = line == "run" or line.startswith(("run ", "run\t"))
        if alias is not None and (chat_only or not raw):
            if not self.runtime_chats and self._status(alias) == "pending":
                raise ValueError("Chat turn pending")
            if self.runtime_chats:
                return self.execute("q.send " + json.dumps({"chat": alias, "prompt": value},
                                                           ensure_ascii=True)).require_success()
            chat = self.chats[alias]
            if any(c in line for c in "\r\n") or line.startswith(("#", "$")):
                self.execute("set " + chat["input"] + " " + json.dumps(value, ensure_ascii=True)).require_success()
                line = chat["input"]
            line = "q " + chat.get("role_name", chat["label"].lower()) + " " + line
        return self.execute(line).require_success()

    def _prompt_target(self, alias, name, deleting, value):
        chat = self.chats[alias]
        if not chat.get("prompt_scope") and not self._bot_prompt(alias):
            raise ValueError("Unselected prompt editor")
        ref = self._prompt_ref(alias, name, mutable=True)
        if not deleting:
            if (type(value) is not str or (not self._bot_prompt(alias) and not value.strip())
                    or len(value.encode("utf-8")) > 32768):
                self.errors.fail("PROMPT_TEXT", "Prompt must be text of at most 32768 UTF-8 bytes", "WEBENGINE")
            refs = self.restricted("ls " + ref + "*").require_success().value
            if ref in refs and type(self.restricted("get " + ref).require_success().value) is not str:
                self.errors.fail("PROMPT_TEXT", "Selected symbol is not text", "WEBENGINE")
        else:
            if type(self.restricted("get " + ref).require_success().value) is not str:
                self.errors.fail("PROMPT_TEXT", "Selected symbol is not text", "WEBENGINE")
            if self.restricted("get " + chat["prompt_selection"]).require_success().value == ref:
                self.errors.fail("PROMPT_BOUND", "Unbind active prompt before deleting", "WEBENGINE")
        return ref

    def _chat_mutation(self, alias, deleting, request, route):
        name = request["name"]
        if (not deleting or name == self.site_identity or name not in self.chats
                or self.chats[name]["root"] != "#BOT." + name):
            raise ValueError("Unselected BOT deletion")
        return "#BOT." + name, None

    def _symbol_mutation(self, alias, deleting, request, route):
        return self._symbol_target(route, deleting, request), request.get("value")

    def _routine_mutation(self, alias, deleting, request, route):
        ref = self._routine_target(alias, request["name"], deleting)
        return ref, None if deleting else routine_value(request["value"])

    def _prompt_mutation(self, alias, deleting, request, route):
        if not self.runtime_chats and self._status(alias) == "pending":
            raise ValueError("Chat turn pending")
        value = request.get("value")
        return self._prompt_target(alias, request["name"], deleting, value), value

    def _object_mutation(self, alias, deleting, request, route):
        if not self.runtime_chats and self._status(alias) == "pending":
            raise ValueError("Chat turn pending")
        mode = self.routes[route][1].split("_", 1)[0]
        ref = self._definition_ref(alias, mode, request["name"])
        value = request.get("value")
        if not deleting and type(value) is not dict:
            raise ValueError("Object definition required")
        return ref, value

    def _mutate(self, address, alias, operation, request):
        """One verb; delegate validation by the admitted caller, not payload."""
        route = address.split(":")[-2].partition(".")[0]
        _, kind = self.routes[route]
        validator = {
            "chat_navigation": self._chat_mutation,
            "symboleditor": self._symbol_mutation,
            "routine_editor": self._routine_mutation,
            "prompt_editor": self._prompt_mutation,
            "tool_editor": self._object_mutation,
            "mcp_editor": self._object_mutation,
        }.get(kind)
        if validator is None:
            raise ValueError("Unselected definition operation")
        deleting = operation == "delete"
        required = {"name"} | (set() if deleting else {"value"})
        if kind == "symboleditor":
            required |= {"expected", "present"}
        if (type(request) is not dict or set(request) != required
                or type(request["name"]) is not str):
            raise ValueError("Invalid definition mutation")
        ref, value = validator(alias, deleting, request, route)
        if deleting:
            return self.execute("delete " + ref)
        return self.execute("set " + ref + " " + json.dumps(value, ensure_ascii=True, allow_nan=False))

    def write(self, address, value):
        alias, operation = self._select(address, "#REST:panel:", (
            "execute", "send", "save", "delete", "prompt_bind", "prompt_collection",
            "model_select", "stream_settings", "routine_selection", "mcp_discover", "role_select"))
        if operation in ("save", "delete"):
            return self._mutate(address, alias, operation, value)
        if operation == "execute":
            if self.binding.declared_endpoint().get("visibility") not in ("local", "lan"):
                raise ValueError("CS requires trusted local/LAN ingress")
            self._cs_response = None
            self._cs_trace = None
            if type(value) is dict:
                # Explicit human Run action, not provider output or a BOT grant.
                if (set(value) != {"command"} or type(value["command"]) is not str
                        or not value["command"].strip() or len(value["command"].encode("utf-8")) > 16384
                        or any(c in value["command"] for c in ("\r", "\n", "\x00"))):
                    raise ValueError("Invalid human CS input")
                result = self.execute(value["command"].strip()).require_success()
            else:
                result = self._submit_cs(alias, value)
            if getattr(result, "routine_trace", None) is not None:
                self._cs_trace = ("?" + address[1:].rsplit(":", 1)[0] + ":routine_trace", result)
            self._cs_response = ("?" + address[1:], result.cso())
            return success()
        if operation == "mcp_discover":
            return self._discover(alias, value)
        if operation == "role_select":
            if self._status(alias) == "pending":
                raise ValueError("Finish or cancel the current chat turn first")
            if type(value) is not str or value not in {
                    row["name"] for row in self._role_inventory(alias)["roles"]}:
                raise ValueError("Unselected chat role")
            root = self.chats[alias]["root"]
            declaration = self.restricted("get " + root).require_success().value
            return self.execute("set " + root + " " + json.dumps(dict(declaration, role=value), ensure_ascii=True))
        if operation == "routine_selection":
            if type(value) is not str or (value and value not in self._routine_inventory(alias)):
                raise ValueError("Unselected parent routine")
            root = self.chats[alias]["root"]
            declaration = dict(self.restricted("get " + root).require_success().value)
            if value:
                declaration["routine"] = value
            else:
                declaration.pop("routine", None)
            return self.execute("set " + root + " " + json.dumps(declaration, ensure_ascii=True))
        if operation == "stream_settings":
            root = self.chats[alias]["root"]
            declaration = self.restricted("get " + root).require_success().value
            # Reuse the BOT declaration's existing validated publication path.
            return self.execute("set " + root + " " + json.dumps(dict(declaration, stream_view=value), ensure_ascii=True))
        if operation == "model_select":
            if not callable(self.model_select) or (not self.runtime_chats and self._status(alias) == "pending"):
                raise ValueError("Unselected model selector or chat busy")
            result = self.model_select(alias, value)
            result.require_success()
            if not self.runtime_chats:
                self.jobs.pop(alias, None)
            self.metrics.pop(alias, None)
            return success()
        if operation != "send":
            if not self.runtime_chats and self._status(alias) == "pending":
                raise ValueError("Chat turn pending")
            chat = self.chats[alias]
            if not chat.get("prompt_scope") and not self._bot_prompt(alias):
                raise ValueError("Unselected prompt editor")
            if operation == "prompt_collection":
                if not self._bot_prompt(alias):
                    raise ValueError("Unselected BOT prompt collection")
                from system.lib.contracts.symbol_syntax import prompt_collection
                root = chat["root"]
                declaration = self.restricted("get " + root).require_success().value
                updated = dict(declaration)
                if value == "":
                    updated.pop("prompt_collection", None)
                else:
                    try:
                        collection = prompt_collection(value)
                    except ValueError:
                        self.errors.fail("PROMPT_COLLECTION", "Select a named # or $ collection", "WEBENGINE")
                    self.restricted("ls " + collection + "*").require_success()
                    updated["prompt_collection"] = collection
                return self.execute("set " + root + " " + json.dumps(updated, ensure_ascii=True))
            if operation == "prompt_bind":
                ref = "" if value == "" else self._prompt_ref(alias, value)
                if ref and not self._bot_prompt(alias):
                    self.restricted("get " + ref).require_success()
                return self.execute("set " + chat["prompt_selection"] + " " + json.dumps(ref))
            raise ValueError("Unselected prompt operation")
        self._cs_trace = None
        pending = self._submit_cs(alias, value, chat_only=True)
        if not isinstance(pending, PendingOutcome):
            if (self.runtime_chats and value == "/clear" and
                    pending.value == {"cleared": self.chats[alias]["history"]}):
                target = pending.value["cleared"]
                for name, chat in self.chats.items():
                    if chat["history"] == target:
                        self.jobs.pop(name, None)
                        self.metrics.pop(name, None)
                return success()
            raise ValueError("Selected Q command did not admit a deferred turn")
        self.jobs[alias] = pending
        return success()
