# SmartPantry PoC

Lightweight proof-of-concept for the SmartPantry project using Streamlit.

## Features
- Upload a photo (or pick a simulated scene) to detect ingredients (ML stubbed).
- Add detected items to a local pantry (SQLite).
- Suggest recipes based on pantry contents (local recipes.json).
- Manage shopping list and pantry items.


## How to run the PoC (quick steps)

1. Copy files into a folder named `smartpantry-poc`.
2. Ensure Python 3.9+ is installed.
3. (Optional) create and activate virtual environment.
4. Install requirements: `pip install -r requirements.txt`
5. Run: `streamlit run app.py`
6. Use the UI: Upload an image or choose a simulated scene, detect, add to pantry, view recipes.

