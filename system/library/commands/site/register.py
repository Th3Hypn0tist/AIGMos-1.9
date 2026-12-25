# deps: []
# libs: []
# target: CP
"""Explicit local or authenticated selected SITE command composition."""
from system.library.commands.site.tree import bind as bind_tree
from system.library.commands.site.preview import bind as bind_preview
from system.library.commands.site.publish import bind as bind_publish
from system.library.commands.site.edit import bind as bind_edit
from system.library.commands.site.open import bind as bind_open
from system.library.commands.site.save import bind as bind_save


def register(registry, errors, state, project, layout, draft_type,
             resolve_template, root_seed, editor_seed, published=None):
    # state is the selected BOOT command facade, guarded when AC is active.
    handlers = (
        ("tree", bind_tree(errors, state, project, published), "read"),
        ("preview", bind_preview(errors, state, project, layout), "read"),
        ("edit", bind_edit(errors, draft_type), "read"),
        ("open", bind_open(errors, state, draft_type, resolve_template,
                           root_seed, editor_seed), "read"),
        ("save", bind_save(errors, state, project), "write"),
        ("publish", bind_publish(errors, state, project), "write"),
    )
    for name, handler, effect in handlers:
        registry.register_source("/system/library/commands/site/" + name + ".py",
                                 handler, effect=effect)
