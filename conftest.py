import sys
import os

# Root conftest to ensure current directory is in PYTHONPATH for tests
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
