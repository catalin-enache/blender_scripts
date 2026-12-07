"""What the tests of the repository's own tooling share: ROOT, the repository's root. They run outside Blender, with
pytest."""

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
