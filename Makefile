PYTHON ?= python

.PHONY: extract validate build-marts dashboard test

extract:
	$(PYTHON) -m biathlon.data.extract

validate:
	$(PYTHON) -m biathlon.data.validate

build-marts:
	$(PYTHON) -m biathlon.data.build_marts

dashboard:
	streamlit run src/biathlon/dashboard/app.py

test:
	pytest
