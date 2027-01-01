"""Build the API reference from the installed Aunis release."""

import sys
from pathlib import Path

import aunis

sys.path.insert(0, str(Path(__file__).resolve().parent))
project = "Aunis"
release = aunis.__version__
extensions = ["sphinx.ext.autodoc", "numpydoc", "sphinx.ext.githubpages", "public_api"]
numpydoc_show_class_members = False
numpydoc_class_members_toctree = False
autodoc_typehints = "none"
autodoc_inherit_docstrings = False
autodoc_member_order = "bysource"
add_module_names = False
html_theme = "basic"
templates_path = ["_templates"]
html_static_path = ["_static"]
html_css_files = ["site.css"]
html_js_files = ["site.js"]
html_title = "Aunis"
html_favicon = "_static/aunis.svg"
html_copy_source = False
html_show_sourcelink = False
exclude_patterns = ["_build", "README.rst"]
pygments_style = "friendly"
html_context = {"sections": [
    ("Getting started", "start"), ("Graphical interface", "gui"),
    ("Scripting", "scripting"), ("Python API", "python"), ("API reference", "api")
]}
if tags.has("manual"):
    exclude_patterns += ["api.rst", "_generated/api.inc"]
