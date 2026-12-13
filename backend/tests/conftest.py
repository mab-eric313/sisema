import os
from collections.abc import Generator

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine as sa_create_engine
from sqlmodel import Session, delete

from alembic import command

# Priority 1: Always prioritize DATABASE_URL from active shell env vars
# over .env files or hardcoded defaults.  This MUST happen before the
# Settings / engine classes below read os.environ (pydantic v2 captures
# values at instantiation, not lazily).
_shell_db = os.environ.get("DATABASE_URL")
if _shell_db:
    os.environ["DATABASE_URL"] = _shell_db

from core.config import settings
from core.db import engine as _original_engine
from core.db import init_db
from main import app
from modules.item.item_model import Item
from modules.user.user_model import User
from tests.utils.user import authentication_token_from_email

# Re-create the engine with the (possibly overridden) DATABASE_URL so it
# always connects to the same DB that Alembic will migrate.
_test_url = os.environ.get("DATABASE_URL")
if _test_url:
    _original_engine.dispose()
    engine = sa_create_engine(_test_url, pool_pre_ping=True)
else:
    engine = _original_engine


@pytest.fixture(scope="session", autouse=True)
def db() -> Generator[Session]:
    database_url = os.environ.get("DATABASE_URL")
    config = Config("alembic.ini")
    if database_url:
        config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    else:
        config.set_main_option("sqlalchemy.url", str(engine.url))
    command.upgrade(config, "head")
    with Session(engine) as session:
        init_db(session)
        yield session
        from modules.aspirasi.aspirasi_model import Aspirasi
        from modules.aspirasi_tindak_lanjut.aspirasi_tindak_lanjut_model import (
            AspirasiTindakLanjut,
        )

        session.execute(delete(AspirasiTindakLanjut))
        session.execute(delete(Aspirasi))
        from modules.user_role.user_role_model import UserRole

        session.execute(delete(UserRole))
        statement = delete(Item)
        session.execute(statement)
        statement = delete(User)
        session.execute(statement)
        session.commit()


@pytest.fixture(scope="module")
def client() -> Generator[TestClient]:
    with TestClient(app) as c:
        yield c


# @pytest.fixture(scope="module")
# def superuser_token_headers(client: TestClient) -> dict[str, str]:
#     return get_superuser_token_headers(client)
#
#
@pytest.fixture(scope="module")
def normal_user_token_headers(client: TestClient, db: Session) -> dict[str, str]:
    return authentication_token_from_email(
        client=client, email=settings.EMAIL_TEST_USER, db=db
    )
