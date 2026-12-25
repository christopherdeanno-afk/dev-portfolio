PYTHON ?= python3
PROJECT_TARGET ?= ../DevPlaybookClone
PROJECT_NAME ?= DevPlaybook Clone

.PHONY: audit validate check map gui expansion strainer config test run launch smoke profile editor clone

audit:
	$(PYTHON) developer_tools/component_manager.py audit

validate:
	$(PYTHON) logic_path.py --validate

check: audit validate test

map:
	$(PYTHON) logic_path.py

gui:
	$(PYTHON) logic_path.py gui

expansion:
	$(PYTHON) logic_path.py expansion

strainer:
	$(PYTHON) logic_path.py strainer

config:
	$(PYTHON) logic_path.py config

test:
	$(PYTHON) -m pytest -p no:cacheprovider

run:
	$(PYTHON) main.py

launch:
	$(PYTHON) application_launcher.py

smoke:
	$(PYTHON) application_launcher.py --smoke-test

profile:
	$(PYTHON) developer_tools/component_manager.py profile show

editor:
	$(PYTHON) developer_tools/atomic_code_editor.py

clone:
	$(PYTHON) developer_tools/create_project.py "$(PROJECT_TARGET)" --project-name "$(PROJECT_NAME)"
