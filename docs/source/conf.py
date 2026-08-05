# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

# Aliased with a leading underscore on purpose. Sphinx reads every public name
# in this file as a config value, and "version" is one of its own keys.
from importlib.metadata import version as _package_version

project = "gcode-nc"
copyright = "2026, Josua Blejeru"
author = "Josua Blejeru"
# pyproject.toml holds the one version. A second copy here would drift after a
# release, and the documentation would then name the wrong version.
release = _package_version("gcode-nc")

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    "sphinx.ext.autodoc",
    # The docstrings use Google style ("Args:", "Returns:"). Without napoleon,
    # autodoc shows those sections as unformatted text.
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "myst_parser",
]

templates_path = ["_templates"]
exclude_patterns = []

# The pages are Markdown, because each code sample is a doctest. A fenced block
# is easier to read than a directive.
source_suffix = {".rst": "restructuredtext", ".md": "markdown"}

autodoc_member_order = "bysource"
autodoc_typehints = "description"

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = "furo"
html_static_path = ["_static"]
html_title = "gcode-nc"
