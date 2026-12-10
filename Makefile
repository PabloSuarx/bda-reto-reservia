.PHONY: check reto release reset

check:            ## todos los tests
	pytest

reto:             ## un reto: make reto N=3
	pytest tests/test_reto$(N)*.py

release:          ## la empresa publica la nueva versión de la app
	python -m empresa.release

reset:            ## vuelve a dejar la empresa como el primer día
	python -m empresa.sembrar --reset
