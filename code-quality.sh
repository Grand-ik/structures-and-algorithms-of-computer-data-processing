#!/bin/bash
ruff check .
ruff format --check .
mypy .