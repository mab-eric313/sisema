#! /usr/bin/env bash

set -e
set -x

# Run migrations
uv run alembic upgrade head

# Create initial data in DB
uv run python -m initial_data

if [[ "$1" == "dev" ]]; then
	echo "Running seeder"
	uv run python -m scripts.seeder
else
	echo "Finish without running seeder"
fi
