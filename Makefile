PYTHON ?= python3

.PHONY: extract validate build-marts metadata dashboard test

extract:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.extract

validate:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.validate

build-marts:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.build_marts

metadata:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.metadata_report

dashboard:
	streamlit run src/biathlon/dashboard/app.py

test:
	pytest
