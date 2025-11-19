import os
import pytest
from db import PantryDB

@pytest.fixture
def temp_db(tmp_path):
    db_file = tmp_path / "test.db"
    db = PantryDB(str(db_file))
    yield db
    db.close()

def test_add_and_retrieve_items(temp_db):
    temp_db.add_item("apple", 2)
    temp_db.add_item("banana", 1)
    items = temp_db.get_item_names()
    assert "apple" in items
    assert "banana" in items

def test_remove_item(temp_db):
    temp_db.add_item("bread", 1)
    temp_db.remove_item("bread")
    assert "bread" not in temp_db.get_item_names()

def test_shopping_list(temp_db):
    temp_db.add_shopping_item("milk")
    sl = temp_db.get_shopping_list()
    assert "milk" in sl
    temp_db.remove_shopping_item("milk")
    assert "milk" not in temp_db.get_shopping_list()
