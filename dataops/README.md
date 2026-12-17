# DataOps release validation lab
Run from repository root: python -m unittest discover -s tests -v && python src/generate_data.py && python src/pipeline.py && python dataops/gate.py
The gate validates the quality report before promotion. This is a local release gate, not a deployed CD platform.
