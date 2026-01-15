PYTHON ?= python3
VENV ?= .venv
PIP := $(VENV)/bin/pip
FLASK := $(VENV)/bin/flask
OS := $(shell uname -s)

.PHONY: venv install run clean install-libreoffice

venv:
	$(PYTHON) -m venv $(VENV)

install: venv install-libreoffice
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

run:
	$(FLASK) --app app run --host 127.0.0.1 --port 5000

clean:
	rm -rf $(VENV)

install-libreoffice:
ifeq ($(OS),Darwin)
	@if ! command -v soffice >/dev/null 2>&1; then \
		if command -v brew >/dev/null 2>&1; then \
			brew install --cask libreoffice; \
		else \
			echo "Homebrew not found. Install LibreOffice manually."; \
			exit 1; \
		fi; \
	fi
else
	@if ! command -v soffice >/dev/null 2>&1; then \
		if command -v apt-get >/dev/null 2>&1; then \
			sudo apt-get update && sudo apt-get install -y libreoffice; \
		elif command -v dnf >/dev/null 2>&1; then \
			sudo dnf install -y libreoffice; \
		elif command -v yum >/dev/null 2>&1; then \
			sudo yum install -y libreoffice; \
		else \
			echo "No supported package manager found. Install LibreOffice manually."; \
			exit 1; \
		fi; \
	fi
endif
