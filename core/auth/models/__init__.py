# Import all Python files in the models folder
from .login_handler import *


# Optional: you can also dynamically import all files automatically:
import os
import importlib

for file in os.listdir(os.path.dirname(__file__)):
    if file.endswith(".py") and file != "__init__.py":
        module_name = file[:-3]
        importlib.import_module(f".{module_name}", package=__package__)
