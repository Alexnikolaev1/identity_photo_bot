import os

os.environ.setdefault("TELEGRAM_BOT_TOKEN", "0000000000:TEST_TOKEN_FOR_PYTEST")
os.environ.setdefault("GEMINI_API_KEY", "test_gemini_key")

import pytest
import pytest_asyncio

from db.client import DbClient
from db.schema import SQLITE_SCHEMA


@pytest_asyncio.fixture
async def db(tmp_path):
    db_path = str(tmp_path / "test.db")
    DbClient.configure(database_url=None, sqlite_path=db_path)
    await DbClient.init_pool()
    await DbClient.executescript(SQLITE_SCHEMA)
    yield DbClient
    await DbClient.close()
