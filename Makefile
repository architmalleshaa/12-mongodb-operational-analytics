.PHONY: setup data run scale-recovery test status evidence
setup:
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt

data:
	PYTHONPATH=src .venv/bin/python scripts/generate_data.py

run:
	PYTHONPATH=src .venv/bin/python scripts/run_pipeline.py

scale-recovery:
	PYTHONPATH=src .venv/bin/python scripts/run_scale_recovery.py

test:
	PYTHONPATH=src .venv/bin/python -m unittest discover -s tests -v

status evidence:
	@python3 scripts/evidence_gate.py
