# Minimal makefile for Sphinx documentation
#

# You can set these variables from the command line, and also
# from the environment for the first two.
SPHINXOPTS    ?=
SPHINXBUILD   ?= sphinx-build
SOURCEDIR     = source
BUILDDIR      = build
PYTHON        ?= python3
PORT          ?= 8000

# Put it first so that "make" without argument is like "make help".
help:
	@$(SPHINXBUILD) -M help "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)

# Build the documentation, then serve it on a local web server.
# Change the port with: make serve PORT=9000
serve: html
	@echo
	@echo "Documentation on http://127.0.0.1:$(PORT)/"
	@echo "Press Ctrl+C to stop the server."
	@echo
	@$(PYTHON) -m http.server $(PORT) --bind 127.0.0.1 --directory "$(BUILDDIR)/html"

# An explicit target takes precedence over the catch-all rule below, so both
# "serve" and "help" must stay above it and stay in .PHONY.
.PHONY: help serve Makefile

# Catch-all target: route all unknown targets to Sphinx using the new
# "make mode" option.  $(O) is meant as a shortcut for $(SPHINXOPTS).
%: Makefile
	@$(SPHINXBUILD) -M $@ "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)
