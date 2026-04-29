"""
plugins/plugin_registry.py — Auto-discovers and loads all language plugins.

On startup it scans the plugins/ folder for any file named lang_*.py,
imports it, finds the LanguagePlugin subclass, and registers it.

This means adding a new language = dropping one file. Zero config.
"""

import os
import importlib
import inspect
from .plugin_base import LanguagePlugin


class PluginRegistry:
    """
    Singleton registry of all available language plugins.

    Usage:
        registry = PluginRegistry()
        registry.load_all()

        plugin = registry.get('java')
        code   = plugin.generate(intent)

        all_plugins = registry.list_all()
    """

    def __init__(self):
        self._plugins: dict[str, LanguagePlugin] = {}

    def load_all(self, plugin_dir: str | None = None):
        """
        Scans plugin_dir for lang_*.py files and registers each plugin found.
        If plugin_dir is None, uses the directory of this file.
        """
        if plugin_dir is None:
            plugin_dir = os.path.dirname(__file__)

        for filename in sorted(os.listdir(plugin_dir)):
            if filename.startswith("lang_") and filename.endswith(".py"):
                module_name = filename[:-3]  # strip .py
                try:
                    module = importlib.import_module(f"plugins.{module_name}")
                    self._register_from_module(module, filename)
                except Exception as e:
                    print(f"  [PluginRegistry] Failed to load {filename}: {e}")

    def _register_from_module(self, module, filename: str):
        """Find the LanguagePlugin subclass in a module and register it."""
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if (issubclass(obj, LanguagePlugin)
                    and obj is not LanguagePlugin):
                instance = obj()
                self._plugins[instance.language_id] = instance
                print(f"  [PluginRegistry] Loaded: {instance.language_name} "
                      f"(v{instance.version}) from {filename}")
                return

    def register(self, plugin: LanguagePlugin):
        """Manually register a plugin instance."""
        self._plugins[plugin.language_id] = plugin

    def get(self, language_id: str) -> LanguagePlugin | None:
        """Get a plugin by language ID. Returns None if not found."""
        return self._plugins.get(language_id.lower())

    def has(self, language_id: str) -> bool:
        return language_id.lower() in self._plugins

    def list_all(self) -> list[dict]:
        """Returns info dicts for all registered plugins."""
        return [p.info() for p in self._plugins.values()]

    def all_language_ids(self) -> list[str]:
        return list(self._plugins.keys())

    def __len__(self):
        return len(self._plugins)

    def __repr__(self):
        ids = list(self._plugins.keys())
        return f"PluginRegistry({ids})"