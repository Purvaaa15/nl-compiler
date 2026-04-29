"""
codegen/js_gen.py  —  JavaScript code generator
"""

from .base   import BaseCodeGenerator
from parser.parser import Intent
from templates import ALL_TEMPLATES


class JSGenerator(BaseCodeGenerator):

    @property
    def language(self) -> str:
        return "JavaScript"

    @property
    def file_extension(self) -> str:
        return "js"

    def generate(self, intent: Intent) -> str:
        templates = ALL_TEMPLATES["js"]
        action    = intent.action or "default"
        template  = templates.get(action, templates["default"])
        header    = self._make_header(intent)
        return header + "\n\n" + template.strip()