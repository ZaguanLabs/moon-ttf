PYTHON := .venv/bin/python

.PHONY: all font specimens test verify

all: font specimens test

.venv:
	uv venv .venv
	uv pip install --python $(PYTHON) -r requirements.txt

font: .venv
	$(PYTHON) src/build.py

specimens: font
	$(PYTHON) src/render.py

test: font
	$(PYTHON) -m unittest discover -s tests -v

verify: all
	fc-validate dist/Moon-Regular.ttf dist/Moon-Bold.ttf dist/Moon-Italic.ttf dist/Moon-BoldItalic.ttf
