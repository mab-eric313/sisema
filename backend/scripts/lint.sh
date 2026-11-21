#!/usr/bin/env bash

set -e
set -x

mypy .
ty check .
ruff check .
ruff format . --check
