.PHONY: run dev install migrate worker beat flower

install:
	pip install -r requirements.txt

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

dev:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-level debug

worker:
	celery -A app.workers.celery_app worker --loglevel=info

beat:
	celery -A app.workers.celery_app beat --loglevel=info

flower:
	celery -A app.workers.celery_app flower --port=5555

lint:
	ruff check app/

format:
	ruff format app/
