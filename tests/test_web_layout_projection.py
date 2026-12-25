"""Owner-run checks for the shared .tmpl presentation projection."""
import unittest
from system.view.engine import (
    MAX_DEPTH, PanelRegistry, ViewEngine, parse_template, project_site_layout,
    project_site_tree, project_web_layout, resolve_template,
)
from system.lib.panel.model import ViewFrame


class WebLayoutProjectionTests(unittest.TestCase):
    def test_nested_layout_preserves_order_and_strips_panel_bindings(self):
        layout = project_web_layout(
            '<layout title="Coder"><row h=60><cell w=40>'
            '<q id=chat role="private-role">Plain text'
            '</cell><cell><row><cs id=input qtarget="|:chat"></row>'
            '</cell></row></layout>'
        )
        self.assertEqual(layout, {"type": "layout", "children": [
            {"type": "row", "h": 60, "cells": [
                {"type": "cell", "w": 40, "children": [
                    {"type": "panel", "id": "chat"},
                    {"type": "text", "value": "Plain text"},
                ]},
                {"type": "cell", "children": [
                    {"type": "row", "cells": [{"type": "cell", "children": [
                        {"type": "panel", "id": "input"}
                    ]}]}
                ]},
            ]}
        ]})

    def test_duplicate_identity_rejected(self):
        with self.assertRaises(ValueError):
            project_web_layout('<row><q id=x><cs id=x></row>')


class SelectedSiteTests(unittest.TestCase):
    def setUp(self):
        self.templates = {
            "index.tmpl": '<layout title="Home"><row><monitor id=home></row></layout>',
            "coder/index.tmpl": '<layout title="Coder"><include src="parts/outer.tmpl"></layout>',
            "coder/routine.tmpl": '<layout title="Routine"><row><monitor id=routine></row></layout>',
            "parts/outer.tmpl": '<layout><row h=60><cell w=40>'
                                '<include src="parts/inner.tmpl"></cell>'
                                '<cell><monitor id=status target="$private:status">'
                                '</cell></row></layout>',
            "parts/inner.tmpl": '<row><label id=title input="|:title"></row>',
        }

    def test_same_resolver_for_view_and_web(self):
        attrs_seen = []

        class Panel:
            def frame(self):
                return ViewFrame("Panel", "", ("line",))

        def factory(attrs):
            attrs_seen.append(attrs)
            return Panel()

        registry = PanelRegistry()
        registry.register("label", factory)
        registry.register("monitor", factory)
        registry.seal()
        view = ViewEngine(registry).compose_site(self.templates, "coder/index.tmpl")
        try:
            self.assertEqual(view.title, "Coder")
            self.assertEqual([key for key, _ in view.frames()], ["title", "status"])
            self.assertEqual(attrs_seen, [
                {"input": "|:title"}, {"target": "$private:status"},
            ])
            placed = [key for key, _, _ in view.layout(100, 40)]
            self.assertEqual(placed, ["title", "status"])
            self.assertEqual(project_site_layout(self.templates, "coder/index.tmpl"),
                             {"type": "layout", "children": [
                {"type": "row", "h": 60, "cells": [
                    {"type": "cell", "w": 40, "children": [
                        {"type": "row", "cells": [
                            {"type": "cell", "children": [{"type": "panel", "id": "title"}]}
                        ]}
                    ]},
                    {"type": "cell", "children": [{"type": "panel", "id": "status"}]},
                ]}
            ]})
        finally:
            view.close()

    def test_site_tree_is_derived_not_a_second_hierarchy(self):
        self.assertEqual(project_site_tree(self.templates, {
            "coder/routine.tmpl": "routine-page",
            "coder/index.tmpl": "coder-page",
            "index.tmpl": "root-page",
        }), {"id": "root-page", "label": "Home", "path": "/", "children": [
            {"id": "coder-page", "label": "Coder", "path": "/coder", "children": [
                {"id": "routine-page", "label": "Routine", "path": "/coder/routine",
                 "children": []},
            ]},
        ]})

    def test_site_rejects_missing_index_duplicate_id_and_path(self):
        self.templates["coder.tmpl"] = self.templates["index.tmpl"]
        for pages in (
            {"coder/index.tmpl": "coder"},
            {"index.tmpl": "root", "coder/routine.tmpl": "routine"},
            {"index.tmpl": "same", "coder/index.tmpl": "same"},
            {"index.tmpl": "root", "coder/index.tmpl": "coder", "coder.tmpl": "other"},
            {"index.tmpl": "root", "missing.tmpl": "missing"},
        ):
            with self.subTest(pages=pages), self.assertRaises(ValueError):
                project_site_tree(self.templates, pages)

    def test_include_rejects_unselected_and_unsafe_paths(self):
        for src in ("missing.tmpl", "../index.tmpl", "/index.tmpl",
                    "parts//inner.tmpl", "parts/./inner.tmpl",
                    "parts\\\\inner.tmpl", "parts/inner.py", "parts/%2e%2e/index.tmpl"):
            with self.subTest(src=src), self.assertRaises(ValueError):
                resolve_template({"index.tmpl": '<layout><include src="' + src +
                                  '"></layout>'}, "index.tmpl")
        with self.assertRaises(ValueError):
            parse_template('<row><include src="parts/inner.tmpl"></row>')

    def test_include_rejects_cycles_duplicate_and_implicit_ids(self):
        include = '<include src="part.tmpl">'
        for part in ('<layout><include src="index.tmpl"></layout>',
                     '<row><label></row>', '<row><label id=x></row>'):
            with self.subTest(part=part), self.assertRaises(ValueError):
                resolve_template({"index.tmpl": '<layout>' + include + include + '</layout>',
                                  "part.tmpl": part}, "index.tmpl")

    def test_include_rejects_malformed_fragment_and_depth(self):
        with self.assertRaises(ValueError):
            resolve_template({"index.tmpl": '<layout><include src="part.tmpl"></layout>',
                              "part.tmpl": '<layout><row><label id=x></layout>'},
                             "index.tmpl")
        templates = {str(i) + ".tmpl": '<layout><include src="' + str(i + 1) +
                     '.tmpl"></layout>' for i in range(MAX_DEPTH)}
        templates[str(MAX_DEPTH) + ".tmpl"] = '<row><label id=x></row>'
        with self.assertRaises(ValueError):
            resolve_template(templates, "0.tmpl")

    def test_include_rejects_expansion_byte_budget(self):
        part = '<row><label id=x>' + "a" * 33000 + '</row>'
        with self.assertRaisesRegex(ValueError, "expansion too large"):
            resolve_template({"index.tmpl": '<layout><include src="part.tmpl">'
                              '<include src="part.tmpl"></layout>', "part.tmpl": part},
                             "index.tmpl")


if __name__ == "__main__":
    unittest.main()
