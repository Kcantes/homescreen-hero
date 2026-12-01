from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional

from sqlalchemy import select

from .base import session_scope
from .models import CollectionItemSort


def get_collection_item_sorts() -> Dict[str, str]:
    # Return the per-collection item sort overrides, keyed by collection name
    with session_scope() as db:
        rows = db.execute(select(CollectionItemSort)).scalars().all()
        return {row.collection_name: row.sort for row in rows}


def get_collection_item_sort(collection_name: str) -> Optional[str]:
    with session_scope() as db:
        stmt = select(CollectionItemSort.sort).where(
            CollectionItemSort.collection_name == collection_name
        )
        return db.execute(stmt).scalar_one_or_none()


def set_collection_item_sort(collection_name: str, sort: Optional[str]) -> None:
    # Set the override for a collection. A falsy sort removes it.
    with session_scope() as db:
        stmt = select(CollectionItemSort).where(
            CollectionItemSort.collection_name == collection_name
        )
        existing = db.execute(stmt).scalar_one_or_none()

        if not sort:
            if existing is not None:
                db.delete(existing)
            return

        if existing is None:
            db.add(CollectionItemSort(collection_name=collection_name, sort=sort))
        else:
            existing.sort = sort
            existing.updated_at = datetime.utcnow()


def rename_collection_item_sort(old_name: str, new_name: str) -> None:
    # Keep the override attached to a collection when it is renamed
    if old_name == new_name:
        return
    sort = get_collection_item_sort(old_name)
    if sort is None:
        return
    set_collection_item_sort(old_name, None)
    set_collection_item_sort(new_name, sort)
