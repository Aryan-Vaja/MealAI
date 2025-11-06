# SmartPantry PoC

Lightweight proof-of-concept for the SmartPantry project using Streamlit.

## Features
- Upload a photo (or pick a simulated scene) to detect ingredients (ML stubbed).
- Add detected items to a local pantry (SQLite).
- Suggest recipes based on pantry contents (local recipes.json).
- Manage shopping list and pantry items.

## Setup
1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux/macOS
   venv\Scripts\activate      # Windows
