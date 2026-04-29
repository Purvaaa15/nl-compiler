# templates package
from .python_templates import PYTHON_TEMPLATES
from .c_templates import C_TEMPLATES
from .js_templates import JS_TEMPLATES

ALL_TEMPLATES = {
    "python": PYTHON_TEMPLATES,
    "c":      C_TEMPLATES,
    "js":     JS_TEMPLATES,
}