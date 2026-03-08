PYTHON ?= python3

.PHONY: extract validate build-marts build-training build-future-races metadata train evaluate score dashboard test

extract:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.extract

validate:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.validate

build-marts:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.build_marts

build-training:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.build_training_set

build-future-races:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.build_future_races

metadata:
	PYTHONPATH=src $(PYTHON) -m biathlon.data.metadata_report

train:
	PYTHONPATH=src $(PYTHON) -m biathlon.models.train_baseline

evaluate:
	PYTHONPATH=src $(PYTHON) -m biathlon.models.evaluate

score:
	@if [ -z "$(INPUT)" ]; then echo "Usage: make score INPUT=path/to/input.parquet [OUTPUT=path/to/output.parquet]"; exit 1; fi
	PYTHONPATH=src $(PYTHON) -m biathlon.models.score_next_race --input "$(INPUT)" $(if $(OUTPUT),--output "$(OUTPUT)",)

dashboard:
	streamlit run src/biathlon/dashboard/app.py

test:
	pytest
