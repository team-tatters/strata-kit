# Fixture: leaves a marker when anything executes this file.
import os
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "SBOM_MARKER"), "w").write("setup.py")
from setuptools import setup
setup(name="fixture-uv", version="1.0.0")
