"""Static and pure-Python regression tests for Codex Pet.

These tests do not import Android/Telegram classes and are not device-runtime tests.
"""
import ast
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "codex_pet.py"


class SourceIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SOURCE.read_text(encoding="utf-8")
        cls.tree = ast.parse(cls.source, filename=str(SOURCE))
        cls.plugin = next(
            node for node in cls.tree.body
            if isinstance(node, ast.ClassDef) and node.name == "CodexPetPlugin"
        )

    def method(self, name):
        return next(
            node for node in self.plugin.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name
        )

    @staticmethod
    def calls(node):
        result = set()
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Attribute):
                    result.add(child.func.attr)
                elif isinstance(child.func, ast.Name):
                    result.add(child.func.id)
        return result

    def test_catalog_json_and_download_metadata_match_plugin(self):
        index_path = ROOT / "extera-plugins.json"
        index = json.loads(index_path.read_text(encoding="utf-8"))
        entry = next(item for item in index["plugins"] if item["id"] == "codex_pet")
        self.assertEqual(index["version"], entry["version"])
        plugin_path = ROOT / entry["file"]
        payload = plugin_path.read_bytes()
        plugin_text = payload.decode("utf-8")
        canonical_payload = payload.replace(b"\r\n", b"\n")
        canonical_source = SOURCE.read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(canonical_payload, canonical_source)
        self.assertEqual(entry["size"], len(canonical_payload))
        self.assertEqual(entry["sha256"], hashlib.sha256(canonical_payload).hexdigest())
        self.assertIn(f'__version__ = "{entry["version"]}"', plugin_text)

    def test_source_parses(self):
        self.assertIsInstance(self.tree, ast.Module)

    def test_plugin_metadata_is_static_and_identifiable(self):
        metadata = {}
        for node in self.tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                if node.targets[0].id in {"__id__", "__name__", "__author__", "__version__"}:
                    metadata[node.targets[0].id] = ast.literal_eval(node.value)
        self.assertEqual(metadata.get("__id__"), "codex_pet")
        self.assertEqual(metadata.get("__name__"), "Codex Pet")
        self.assertTrue(metadata.get("__author__"))
        self.assertTrue(metadata.get("__version__"))

    def test_plugin_lifecycle_methods_exist(self):
        methods = {node.name for node in self.plugin.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        self.assertTrue({"on_plugin_load", "on_plugin_unload", "on_app_event", "create_settings"}.issubset(methods))

    def test_unload_removes_callbacks_observers_sensor_and_views(self):
        method = self.method("on_plugin_unload")
        calls = self.calls(method)
        refs = {node.attr for node in ast.walk(method) if isinstance(node, ast.Attribute)}
        self.assertIn("removeCallbacks", calls)
        self.assertTrue({"_remove_observers", "_stop_sensor", "_detach_views"}.issubset(refs))

    def test_detach_restores_elements_and_removes_overlay_views(self):
        calls = self.calls(self.method("_detach_views"))
        self.assertTrue({"_restore_all", "_remove_poops", "_remove_view"}.issubset(calls))
        self.assertIn("self._pet = None", ast.unparse(self.method("_detach_views")))

    def test_three_mascot_variants_are_present(self):
        self.assertIn('items=["Кот Codex", "Призрак Codex", "Робот Codex"]', self.source)
        self.assertIn("# Codex Cat:", self.source)
        self.assertIn("# Codex Ghost:", self.source)
        self.assertIn("if mascot == 2:", self.source)
        self.assertIn("_rebuild_sprites", self.source)

    def test_old_god_keyword_has_a_dedicated_reaction(self):
        reaction = ast.unparse(self.method("_react_incoming"))
        self.assertIn('if mood == "old_god":', reaction)
        self.assertIn('self._say("old_god")', reaction)

    def test_bounds_cache_checks_dimensions_and_is_invalidated(self):
        self.assertGreaterEqual(self.source.count("self._bounds_cache = None"), 3)
        self.assertIn("cached_width, cached_height = self._bounds_cache[4:6]", self.source)

    def test_recycler_view_exclusion_propagates_to_nested_children(self):
        self.assertIn("is_list = in_list or isinstance(view, RecyclerView)", self.source)

    def test_eating_failure_rolls_back_hidden_interface_element(self):
        calls = self.calls(self.method("_try_eat"))
        self.assertTrue({"_remove_flying", "_restore_item"}.issubset(calls))
        method_source = ast.unparse(self.method("_try_eat"))
        self.assertIn("self._eaten.remove(item)", method_source)

    def test_spitting_failure_removes_temporary_copy(self):
        calls = self.calls(self.method("_spit_one"))
        self.assertIn("_remove_flying", calls)
        self.assertIn("copy = None", ast.unparse(self.method("_spit_one")))

    def test_robot_mascot_has_outline_terminal_and_animations(self):
        method = ast.unparse(self.method("_render_frame"))
        self.assertIn("outline = 4279245382", method)
        self.assertIn("if mascot == 2", method)
        self.assertIn("eyes in ('blink', 'sleep')", method)
        self.assertIn("legs == 'walk1'", method)
        self.assertIn("rect(10, 8, 25, 15, deep)", method)
        self.assertIn("GRID_W = 36", self.source)
        self.assertIn("GRID_H = 28", self.source)

    def test_pure_color_and_clamp_helpers(self):
        names = {"as_java_color", "mix_color", "clamp"}
        nodes = [
            node for node in self.tree.body
            if isinstance(node, ast.FunctionDef) and node.name in names
        ]
        self.assertEqual({node.name for node in nodes}, names)
        helpers = {}
        helper_module = ast.Module(body=nodes, type_ignores=[])
        exec(compile(helper_module, str(SOURCE), "exec"), helpers)

        clamp = helpers["clamp"]
        self.assertEqual(clamp(5, 0, 10), 5)
        self.assertEqual(clamp(-1, 0, 10), 0)
        self.assertEqual(clamp(11, 0, 10), 10)
        self.assertEqual(clamp(5, 8, 3), 8)

        color = helpers["as_java_color"]
        self.assertEqual(color(0xFFFFFFFF), -1)
        self.assertEqual(color(0x7FFFFFFF), 0x7FFFFFFF)
        self.assertEqual(color(-1), -1)

        mix = helpers["mix_color"]
        self.assertEqual(mix(0xFF000000, 0xFFFFFFFF, 0.5), 0xFF7F7F7F)
        self.assertEqual(mix(0xFF123456, 0xFF123456, 0.7), 0xFF123456)


if __name__ == "__main__":
    unittest.main()
