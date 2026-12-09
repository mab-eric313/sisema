$ grep -Rn "TODO" . \
    --exclude-dir="node_modules" \
    --exclude-dir=".venv" \
    --exclude-dir=".mypy_cache" \
    --exclude-dir=".git" \
    --exclude-dir="build" \
    --exclude="TODO.md" \
    --exclude="*.bak"

./modules/repositori/repositori_model.py:51:    # TODO(LOW): Add created_at

- TODO(HIGH): Add `__tablename__` to every model
- TODO(HIGH): Bug, violation not null for id_unit in program_kerja using api
	- How to reprodue (use api):
		1. Create unit data
		2. Create periode_kepengurusan data
		3. Create program_kerja data
		4. Read all program_kerja data
	- Error message:
```
 ▕  Started server process [1826132]
 ▕  Waiting for application startup.
 ▕  Application startup complete.
...
/home/eric/Projects/sisema/backend/.venv/lib/python3.14/site-packages/sqlmodel/orm/session.py:141: SAWarning: Object of type <ProgramKerja> not in session, add operation along 'Unit.program_kerja' will not proceed (This warning originated from the Session 'autoflush' process, which was invoked automatically in response to a user-initiated operation. Consider using ``no_autoflush`` context manager if this warning happened while initializing objects.)
...
sqlalchemy.exc.IntegrityError: (raised as a result of Query-invoked autoflush; consider using a session.no_autoflush block if this flush is occurring prematurely)
(psycopg.errors.NotNullViolation) null value in column "id_unit" of relation "programkerja" violates not-null constraint
DETAIL:  Failing row contains (null, proker, lorem ipsum, lorem ipsum, 2026-12-09 08:51:26.158+07, 2026-12-30 08:51:26.158+07, RENCANA, lorem ipsum, 1, 1).
[SQL: UPDATE programkerja SET id_unit=%(id_unit)s::INTEGER WHERE programkerja.id = %(programkerja_id)s::INTEGER]
[parameters: {'id_unit': None, 'programkerja_id': 1}]
```


- TODO(LOW): Create `arsip` model to store deleted `repositori_versi` file
