from .python_gen import PythonGenerator
from .c_gen      import CGenerator
from .js_gen     import JSGenerator

GENERATORS = {
    "python": PythonGenerator,
    "c":      CGenerator,
    "js":     JSGenerator,
}

def get_generator(language: str):
    cls = GENERATORS.get(language.lower())
    if cls is None:
        raise ValueError(f"Unsupported language: '{language}'. Choose: {list(GENERATORS)}")
    return cls()