"""
codegen/c_gen.py  —  C code generator
"""

from .base   import BaseCodeGenerator
from parser.parser import Intent
from templates import ALL_TEMPLATES


class CGenerator(BaseCodeGenerator):

    @property
    def language(self) -> str:
        return "C"

    @property
    def file_extension(self) -> str:
        return "c"

    def generate(self, intent: Intent) -> str:
        templates = ALL_TEMPLATES["c"]
        action    = intent.action or "default"
        template  = templates.get(action, templates["default"])
        header    = self._make_header(intent)
        return header + "\n\n" + template.strip()