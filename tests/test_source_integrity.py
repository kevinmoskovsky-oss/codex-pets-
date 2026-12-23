"""Static integrity checks for Codex Pet; Android runtime tests are separate."""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "codex_pet.py"


class SourceIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SOURCE.read_text(encoding="utf-8")
        cls.tree = ast.parse(cls.source, filename=str(SOURCE))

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
        plugin = next(
            node for node in self.tree.body
            if isinstance(node, ast.ClassDef) and node.name == "CodexPetPlugin"
        )
        methods = {node.name for node in plugin.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        self.assertTrue({"on_plugin_load", "on_plugin_unload", "on_app_event", "create_settings"}.issubset(methods))

    def test_both_mascot_variants_are_present(self):
        self.assertIn('"Codex Cat"', self.source)
        self.assertIn('"Codex Ghost"', self.source)
        self.assertIn("_rebuild_sprites", self.source)

    def test_bounds_cache_is_invalidated_on_rebuild_and_view_creation(self):
        self.assertGreaterEqual(self.source.count("self._bounds_cache = None"), 3)
        self.assertIn("cached_width, cached_height = self._bounds_cache[4:6]", self.source)

    def test_recycler_view_exclusion_propagates_to_nested_children(self):
        self.assertIn("is_list = in_list or isinstance(view, RecyclerView)", self.source)


if __name__ == "__main__":
    unittest.main()
