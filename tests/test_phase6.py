"""
tests/test_phase6.py — Tests for plugins + error recovery
Run: python -m pytest tests/test_phase6.py -v
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from plugins              import registry, LanguagePlugin
from plugins.lang_java    import JavaPlugin
from error_recovery       import ErrorRecoverySuggester
from parser.parser        import Intent


class TestPluginRegistry(unittest.TestCase):

    def setUp(self):
        self.registry = registry
        self.registry.load_all()

    def test_java_plugin_loaded(self):
        self.assertTrue(self.registry.has("java"))

    def test_get_returns_plugin(self):
        plugin = self.registry.get("java")
        self.assertIsNotNone(plugin)
        self.assertIsInstance(plugin, LanguagePlugin)

    def test_list_all_returns_list(self):
        plugins = self.registry.list_all()
        self.assertIsInstance(plugins, list)
        self.assertGreater(len(plugins), 0)

    def test_unknown_language_returns_none(self):
        result = self.registry.get("nonexistent_lang_xyz")
        self.assertIsNone(result)

    def test_registry_len(self):
        self.assertGreater(len(self.registry), 0)


class TestJavaPlugin(unittest.TestCase):

    def setUp(self):
        self.plugin = JavaPlugin()

    def test_language_id(self):
        self.assertEqual(self.plugin.language_id, "java")

    def test_language_name(self):
        self.assertEqual(self.plugin.language_name, "Java")

    def test_file_extension(self):
        self.assertEqual(self.plugin.file_extension, "java")

    def test_supported_actions_not_empty(self):
        self.assertGreater(len(self.plugin.supported_actions()), 0)

    def test_generate_factorial(self):
        intent = Intent(action="factorial", input_type="number",
                        raw_input="print factorial of a number")
        code = self.plugin.generate(intent)
        self.assertIn("factorial", code.lower())
        self.assertIn("public class", code)

    def test_generate_fibonacci(self):
        intent = Intent(action="fibonacci", input_type="number",
                        raw_input="print fibonacci series")
        code = self.plugin.generate(intent)
        self.assertIn("fibonacci", code.lower())

    def test_generate_all_supported_actions(self):
        for action in self.plugin.supported_actions():
            with self.subTest(action=action):
                intent = Intent(action=action, raw_input=f"test {action}")
                code   = self.plugin.generate(intent)
                self.assertIsInstance(code, str)
                self.assertGreater(len(code), 0)

    def test_info_has_required_fields(self):
        info = self.plugin.info()
        self.assertIn("id",        info)
        self.assertIn("name",      info)
        self.assertIn("extension", info)
        self.assertIn("version",   info)
        self.assertIn("actions",   info)


class TestErrorRecovery(unittest.TestCase):

    def setUp(self):
        self.suggester = ErrorRecoverySuggester()

    def test_exact_keyword_match(self):
        result = self.suggester.suggest("prant factorial of a numbr")
        self.assertIsNotNone(result["did_you_mean"])
        self.assertIn("factorial", result["matched_keyword"])

    def test_fuzzy_keyword_match(self):
        # "factoral" is close to "factorial"
        result = self.suggester.suggest("print factoral")
        self.assertIsNotNone(result)

    def test_no_match_still_returns_suggestions(self):
        result = self.suggester.suggest("xyz abc qrs totally random")
        self.assertIn("suggestions", result)
        self.assertIsInstance(result["suggestions"], list)

    def test_suggestions_are_strings(self):
        result = self.suggester.suggest("something prime related")
        for s in result["suggestions"]:
            self.assertIsInstance(s, str)

    def test_explanation_is_string(self):
        result = self.suggester.suggest("factorial number")
        self.assertIsInstance(result["explanation"], str)

    def test_prime_suggestion(self):
        result = self.suggester.suggest("is this number prime")
        self.assertIsNotNone(result["did_you_mean"])

    def test_fibonacci_suggestion(self):
        result = self.suggester.suggest("show fibonacci numbers")
        self.assertIsNotNone(result["did_you_mean"])


if __name__ == "__main__":
    unittest.main(verbosity=2)