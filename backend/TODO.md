$ grep -Rn "TODO" . \
    --exclude-dir="node_modules" \
    --exclude-dir=".venv" \
    --exclude-dir=".mypy_cache" \
    --exclude-dir=".git" \
    --exclude-dir="build" \
    --exclude="TODO.md" \
    --exclude="*.bak"

./core/seeder.py:1:# TODO(MED): Make seed data

- TODO(LOW): Create `arsip` model to store deleted `repositori_versi` file
