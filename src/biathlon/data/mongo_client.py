from __future__ import annotations

from contextlib import contextmanager

from pymongo import MongoClient


@contextmanager
def get_client(uri: str):
    client = MongoClient(uri)
    try:
        yield client
    finally:
        client.close()
