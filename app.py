# app.py
"""
SmartPantry PoC Streamlit app.

Run:
    streamlit run app.py
"""
from datetime import datetime
import io
import os
import sqlite3
from pathlib import Path
from typing import List, Dict

import pandas as pd
import streamlit as st

from db import PantryDB
from ml_stub import detect_ingredients_from_image
from recipes import fetch_recipes_from_api, fetch_recipe_details
from utils import format_datetime

# Constants
DATA_DIR = Path(__file__).parent / "data"
RECIPES_FILE = DATA_DIR / "recipes.json"
DB_FILE = Path(__file__).parent / "pantry.db"

# Ensure data dir exists
DATA_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="SmartPantry PoC", layout="wide")

# Initialize DB connection wrapper
db = PantryDB(str(DB_FILE))


def main() -> None:
    st.title("SmartPantry — Proof of Concept")
    menu = ["Scan", "Pantry", "Recipes", "Shopping List", "About"]
    choice = st.sidebar.selectbox("Menu", menu)

    if choice == "Scan":
        scan_page()
    elif choice == "Pantry":
        pantry_page()
    elif choice == "Recipes":
        recipes_page()
    elif choice == "Shopping List":
        shopping_list_page()
    else:
        about_page()


def scan_page() -> None:
    """Scan page: upload an image and detect ingredients."""
    st.header("Scan your fridge / pantry")
    st.markdown(
        "Upload a photo of your fridge or pantry. The ML is stubbed for demo purposes."
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        uploaded_file = st.file_uploader(
            "Upload an image (jpg/png)", type=["jpg", "jpeg", "png"]
        )

        # Provide simulated scenes as fallback
        st.write("Or choose a simulated scene:")
        scene = st.selectbox(
            "Simulated scene",
            [
                "— select scene —",
                "Breakfast (eggs, milk, bread)",
                "Fruits (apple, banana, orange)",
                "Pasta shelf (pasta, tomato sauce, parmesan)",
            ],
        )

        detect_btn = st.button("Detect Ingredients")

    if uploaded_file is None and scene == "— select scene —":
        st.info("Upload an image or select a simulated scene then click 'Detect Ingredients'.")
        return

    if detect_btn:
        # Read image bytes
        img_bytes = None
        if uploaded_file is not None:
            img_bytes = uploaded_file.read()
            name_hint = uploaded_file.name
        else:
            img_bytes = None
            name_hint = scene

        # Call ML stub to detect ingredients
        detections = detect_ingredients_from_image(img_bytes, hint=name_hint)
        st.success("Detection completed.")
        st.write("Detected items (label : confidence)")

        # Display detections and option to add to pantry
        detected_df = pd.DataFrame(detections)
        st.table(detected_df)

        to_add = []

        for i, d in enumerate(detections):
            label = d["label"]
            conf = d["confidence"]

            # Use index 'i' to make keys unique
            qty = st.number_input(
                f"Add quantity for '{label}' ({conf:.2f})",
                min_value=0,
                step=1,
                key=f"qty_{label}_{i}",
            )
            add_btn = st.checkbox(
                f"Add '{label}' to pantry (#{i + 1})",
                key=f"add_{label}_{i}",
            )
            if add_btn and qty > 0:
                to_add.append((label, qty, conf))

    # Show last scan time
    last = db.get_last_scan_time()
    if last:
        st.caption(f"Last pantry update: {format_datetime(last)}")


def pantry_page() -> None:
    """Pantry viewing and editing page."""
    st.header("Your Pantry")
    df = db.get_all_items_df()
    if df.empty:
        st.info("Your pantry is empty. Go to Scan to add items.")
        return

    st.data_editor(df, key="pantry_editor", num_rows="dynamic")

    st.markdown("---")
    st.write("Manual adjustments")
    col1, col2 = st.columns(2)
    with col1:
        item = st.text_input("Item name to add")
        qty = st.number_input("Quantity", min_value=1, value=1, step=1)
        if st.button("Add item manually"):
            db.add_item(item.strip().lower(), int(qty))
            st.success(f"Added {qty} x {item}")
            st.experimental_rerun()
    with col2:
        rem_item = st.selectbox("Remove item", [""] + db.get_item_names())
        if st.button("Remove selected item"):
            if rem_item:
                db.remove_item(rem_item)
                st.success(f"Removed {rem_item}")
                st.experimental_rerun()


def recipes_page() -> None:
    """Recipe suggestion page (live via Spoonacular)."""
    st.header("Recipe Suggestions (Live)")

    pantry_items = db.get_item_names()
    if not pantry_items:
        st.info("Pantry empty — add items to see recipe suggestions.")
        return

    st.write("Using ingredients:", ", ".join(pantry_items))

    if st.button("Get Recipes"):
        with st.spinner("Fetching recipes..."):
            try:
                recipes = fetch_recipes_from_api(pantry_items)
                if not recipes:
                    st.warning("No recipes found for your current pantry items.")
                    return
            except Exception as e:
                st.error(f"Error fetching recipes: {e}")
                return

            for r in recipes:
                st.subheader(r["title"])
                st.image(r["image"], width=300)
                st.markdown(f"**Uses:** {', '.join(r['used'])}")
                st.markdown(f"**Missing:** {', '.join(r['missing']) or 'None'}")

                with st.expander("Show full recipe"):
                    try:
                        details = fetch_recipe_details(r["id"])
                        st.write(details.get("summary", "No summary available."))
                        st.markdown("### Instructions")
                        st.write(details.get("instructions", "No instructions provided."))
                    except Exception as e:
                        st.error(f"Failed to fetch details: {e}")

def shopping_list_page() -> None:
    """Show and manage shopping list."""
    st.header("Shopping List")
    sl = db.get_shopping_list()
    if not sl:
        st.info("Shopping list empty.")
        return
    for idx, item in enumerate(sl, 1):
        col1, col2 = st.columns([4, 1])
        with col1:
            st.write(f"{idx}. {item}")
        with col2:
            if st.button(f"Remove_{idx}", key=f"remove_{idx}"):
                db.remove_shopping_item(item)
                st.success(f"Removed {item}")
                st.experimental_rerun()


def about_page() -> None:
    st.header("About SmartPantry PoC")
    st.markdown(
        """
        This is a lightweight Proof of Concept for the SmartPantry project.
        - ML is stubbed (see `ml_stub.py`) to simulate detections.
        - Recipes are local JSON (data/recipes.json).
        - Pantry is stored in SQLite (pantry.db).
        """
    )
    st.markdown("**How to extend:** replace `ml_stub.detect_ingredients_from_image` with a real model inference.")

if __name__ == "__main__":
    main()
