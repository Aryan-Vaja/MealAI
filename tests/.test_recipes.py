from recipes import score_recipes

recipes = [
    {"title": "Pasta with Sauce", "ingredients": ["pasta", "tomato sauce", "cheese"]},
    {"title": "Omelette", "ingredients": ["egg", "milk", "butter"]},
]

def test_recipe_scoring_ranks_correctly():
    pantry = ["pasta", "tomato sauce"]
    scored = score_recipes(recipes, pantry, top_k=2)
    assert scored[0]["title"] == "Pasta with Sauce"
    assert scored[0]["score"] > scored[1]["score"]

def test_missing_items_listed():
    pantry = ["egg"]
    scored = score_recipes(recipes, pantry, top_k=2)
    missing = scored[1]["missing"]
    assert "milk" in missing
    assert "butter" in missing
