"""
Ingredient Detection Module
Detects ingredients from fridge/pantry images using computer vision
"""

import cv2
import numpy as np
from PIL import Image
from typing import List, Dict, Tuple
import json


class IngredientDetector:
    """
    Detects ingredients from images of fridges or pantries.
    Uses basic computer vision techniques and a simplified ingredient recognition system.
    """
    
    def __init__(self, model_path: str = None):
        """
        Initialize the ingredient detector.
        
        Args:
            model_path: Path to a pre-trained model (optional, uses built-in detection for now)
        """
        self.model_path = model_path
        # Common ingredient database (simplified for demonstration)
        self.ingredient_database = self._load_ingredient_database()
    
    def _load_ingredient_database(self) -> Dict[str, List[str]]:
        """
        Load a database of common ingredients with their visual characteristics.
        In a production system, this would be a trained ML model.
        """
        return {
            "vegetables": ["tomato", "carrot", "lettuce", "cucumber", "onion", "potato", 
                          "broccoli", "spinach", "bell pepper", "celery"],
            "fruits": ["apple", "banana", "orange", "grape", "strawberry", "blueberry",
                      "lemon", "lime", "watermelon", "pear"],
            "dairy": ["milk", "cheese", "yogurt", "butter", "cream", "eggs"],
            "proteins": ["chicken", "beef", "pork", "fish", "tofu", "beans", "lentils"],
            "grains": ["rice", "pasta", "bread", "flour", "oats", "quinoa"],
            "condiments": ["ketchup", "mustard", "mayonnaise", "soy sauce", "oil", "vinegar"],
            "beverages": ["water", "juice", "soda", "tea", "coffee"]
        }
    
    def detect_ingredients(self, image_path: str) -> List[Dict[str, any]]:
        """
        Detect ingredients from an image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            List of detected ingredients with confidence scores
        """
        try:
            # Load and preprocess image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image from {image_path}")
            
            # Perform detection (simplified for demonstration)
            detected_ingredients = self._analyze_image(image)
            
            return detected_ingredients
        except Exception as e:
            print(f"Error detecting ingredients: {e}")
            return []
    
    def _analyze_image(self, image: np.ndarray) -> List[Dict[str, any]]:
        """
        Analyze the image to detect ingredients.
        This is a simplified version - in production, this would use a trained model.
        
        Args:
            image: OpenCV image array
            
        Returns:
            List of detected ingredients
        """
        # For demonstration, we'll use image analysis to simulate detection
        # In a real system, this would use a trained deep learning model
        
        detected = []
        
        # Analyze image properties
        height, width = image.shape[:2]
        total_pixels = height * width
        
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Detect different color regions (simplified ingredient detection)
        color_regions = self._detect_color_regions(hsv)
        
        # Map colors to likely ingredients (this is highly simplified)
        ingredient_mapping = {
            "red": ["tomato", "apple", "bell pepper", "strawberry"],
            "green": ["lettuce", "cucumber", "broccoli", "spinach", "apple"],
            "yellow": ["banana", "lemon", "cheese", "butter"],
            "orange": ["carrot", "orange", "cheese"],
            "white": ["milk", "eggs", "onion", "tofu"],
            "brown": ["potato", "bread", "chicken"]
        }
        
        for color, percentage in color_regions.items():
            if percentage > 5:  # At least 5% of the image
                if color in ingredient_mapping:
                    for ingredient in ingredient_mapping[color][:2]:  # Take top 2 per color
                        detected.append({
                            "name": ingredient,
                            "confidence": min(0.95, percentage / 10 + 0.3),  # Simulated confidence
                            "category": self._get_category(ingredient)
                        })
        
        # If no ingredients detected by color, return some common items
        if not detected:
            detected = [
                {"name": "milk", "confidence": 0.6, "category": "dairy"},
                {"name": "eggs", "confidence": 0.5, "category": "dairy"},
                {"name": "bread", "confidence": 0.5, "category": "grains"}
            ]
        
        return detected
    
    def _detect_color_regions(self, hsv_image: np.ndarray) -> Dict[str, float]:
        """
        Detect dominant color regions in the image.
        
        Args:
            hsv_image: Image in HSV color space
            
        Returns:
            Dictionary of colors and their percentages
        """
        total_pixels = hsv_image.shape[0] * hsv_image.shape[1]
        color_percentages = {}
        
        # Define color ranges in HSV
        color_ranges = {
            "red": [(0, 50, 50), (10, 255, 255)],
            "red2": [(170, 50, 50), (180, 255, 255)],  # Red wraps around
            "green": [(40, 50, 50), (80, 255, 255)],
            "yellow": [(20, 50, 50), (40, 255, 255)],
            "orange": [(10, 50, 50), (20, 255, 255)],
            "white": [(0, 0, 200), (180, 30, 255)],
            "brown": [(10, 50, 20), (20, 255, 200)]
        }
        
        for color_name, (lower, upper) in color_ranges.items():
            lower = np.array(lower)
            upper = np.array(upper)
            mask = cv2.inRange(hsv_image, lower, upper)
            pixels = cv2.countNonZero(mask)
            percentage = (pixels / total_pixels) * 100
            
            base_color = color_name.replace("2", "")
            if base_color in color_percentages:
                color_percentages[base_color] += percentage
            else:
                color_percentages[base_color] = percentage
        
        return color_percentages
    
    def _get_category(self, ingredient: str) -> str:
        """
        Get the category of an ingredient.
        
        Args:
            ingredient: Name of the ingredient
            
        Returns:
            Category name
        """
        for category, items in self.ingredient_database.items():
            if ingredient in items:
                return category
        return "other"
