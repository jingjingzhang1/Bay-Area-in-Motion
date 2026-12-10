"""Run the whole project: data cleaning -> analysis -> figures.

    python main.py                  # everything, from the project root
    python main.py clean            # only the data cleaning step
    python main.py analyze          # tables in outputs/tables
    python main.py figures          # charts in outputs/figures

This file is the single entry point required for the submission. It calls the same
pipeline as `python -m src.main`; the code lives in the `src/` package (see README).
All paths are relative to this folder (see src/utils/config.py).
"""
from src.main import main

if __name__ == "__main__":
    main()
