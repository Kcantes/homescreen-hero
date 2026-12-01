from contextlib import contextmanager

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from homescreen_hero.core.db import item_sorts
from homescreen_hero.core.db.base import Base


@pytest.fixture
def isolated_db(monkeypatch):
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)

    @contextmanager
    def scope():
        db = factory()
        try:
            yield db
            db.commit()
        finally:
            db.close()

    monkeypatch.setattr(item_sorts, "session_scope", scope)


def test_set_update_and_clear_item_sort(isolated_db):
    item_sorts.set_collection_item_sort("Horror", "random")
    item_sorts.set_collection_item_sort("Action", "rating")
    assert item_sorts.get_collection_item_sorts() == {"Horror": "random", "Action": "rating"}

    item_sorts.set_collection_item_sort("Horror", "recently_added")
    assert item_sorts.get_collection_item_sort("Horror") == "recently_added"

    item_sorts.set_collection_item_sort("Horror", None)
    assert item_sorts.get_collection_item_sort("Horror") is None


def test_rename_moves_item_sort(isolated_db):
    item_sorts.set_collection_item_sort("Old", "random")

    item_sorts.rename_collection_item_sort("Old", "New")

    assert item_sorts.get_collection_item_sorts() == {"New": "random"}
