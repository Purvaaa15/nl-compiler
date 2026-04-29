"""
codegen/python_gen.py  —  Python code generator
"""

from .base   import BaseCodeGenerator
from parser.parser import Intent
from templates import ALL_TEMPLATES


class PythonGenerator(BaseCodeGenerator):

    @property
    def language(self) -> str:
        return "Python"

    @property
    def file_extension(self) -> str:
        return "py"

    def generate(self, intent: Intent) -> str:
        templates = ALL_TEMPLATES["python"]
        action    = intent.action or "default"
        template  = templates.get(action, templates["default"])
        header    = self._make_header(intent)
        return header + "\n\n" + template.strip()