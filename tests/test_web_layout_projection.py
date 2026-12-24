"""Owner-run checks for the shared .tmpl presentation projection."""
import unittest
from system.view.engine import project_web_layout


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


if __name__ == "__main__":
    unittest.main()
