from .plugin_registry import PluginRegistry
from .plugin_base     import LanguagePlugin

# Global registry — loaded once at startup
registry = PluginRegistry()