$ grep -Rn "TODO" . \
    --exclude-dir="node_modules" \
    --exclude-dir=".venv" \
    --exclude-dir=".mypy_cache" \
    --exclude-dir=".git" \
    --exclude-dir="build" \
    --exclude="TODO.md" \
    --exclude="*.bak"

./modules/program_kerja/program_kerja_model.py:18:    # TODO(MED): Add unit and periode_kepengurusan table
./modules/repositori/repositori_model.py:51:    # TODO(LOW): Add created_at

- TODO(LOW): Create `arsip` model to store deleted `repositori_versi` file
