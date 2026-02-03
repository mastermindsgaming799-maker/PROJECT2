#!/usr/bin/env python3
"""Launcher script to run the backend Flask app from the project root.

Run with: `python3 app.py`
This executes `backend/app.py` as a script so users can run the project from the repository root.
"""
import runpy
import os


def main():
    base = os.path.dirname(__file__)
    script = os.path.join(base, 'backend', 'app.py')
    if not os.path.exists(script):
        raise SystemExit(f"backend script not found: {script}")
    runpy.run_path(script, run_name='__main__')

if __name__ == '__main__':
    main()

