run:
	docker build -t yubi-mm .
	docker run --rm yubi-mm

local:
	python -m src.main

test:
	pytest -q