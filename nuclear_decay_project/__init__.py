"""
Nuclear Decay ML - A package for nuclear decay simulation and machine learning

This `__init__.py` file serves multiple purposes for the `nuclear_decay_project` package:
1.  **Package Initialization**: It marks the directory as a Python package.
2.  **Metadata**: It defines package-level metadata such as version, author, and email.
3.  **Module Imports**: It imports key modules from within the package, making their contents directly accessible when the package is imported.
    This simplifies imports for users (e.g., `from nuclear_decay_project import simulation` instead of `from nuclear_decay_project.simulation import simulation`).
"""

# Define package version, author, and email
__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

# Import core modules to make them directly accessible under the package namespace
# This allows users to import functions/classes like `from nuclear_decay_project import some_function`
from .simulation import *
from .bateman_solver import *
from .validation import *
from .ml_models import *
from .data_processing import *