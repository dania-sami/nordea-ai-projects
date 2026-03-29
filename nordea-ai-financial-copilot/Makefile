install:
	pip install -r requirements.txt

run-api:
	PYTHONPATH=src uvicorn app.main:app --reload

run-ui:
	PYTHONPATH=src streamlit run src/ui.py

test:
	PYTHONPATH=src pytest -q
