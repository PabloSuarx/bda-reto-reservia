.PHONY: check challenge release reset

check:            ## all tests
	pytest

challenge:        ## one challenge: make challenge N=3
	pytest tests/test_challenge$(N)*.py

release:          ## the company releases the new version of the app
	python -m company.release

reset:            ## put the company back to day one
	python -m company.seed --reset
