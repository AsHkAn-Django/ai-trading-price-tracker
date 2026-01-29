.PHONY: run clean

run:
	python -m src.main

clean:
	rm -f output/*.csv output/*.png output/*.json
	rm -f logs/*.log