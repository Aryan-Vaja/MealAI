# MealAI 🍳🤖

A smart kitchen app that leverages AI to help you manage your pantry and discover recipes.

## Features

### 📸 Ingredient Detection
Users can take a photo of their fridge or pantry, and the app automatically:
- **Detects what ingredients are visible** using computer vision
- **Updates the virtual pantry inventory** with detected items
- **Tracks ingredient quantities** and confidence levels

### 🍲 Recipe Suggestions
- **Suggests recipes** you can make with available ingredients
- **Shows match percentages** to help you choose recipes
- **Identifies missing ingredients** for recipes you'd like to make

### 🛒 Shopping List Generation
- **Generates shopping lists** for missing items
- **Consolidates items** across multiple recipes
- **Categorizes items** by grocery store sections (Produce, Dairy, etc.)

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/Aryan-Vaja/MealAI.git
cd MealAI
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Interactive Mode (Recommended)

Run the app in interactive mode for a guided experience:

```bash
python3 mealai.py --interactive
```

Or simply:

```bash
python3 mealai.py
```

This will present you with a menu of options:
1. Scan image - Detect ingredients from a photo
2. Show pantry - View your current inventory
3. Suggest recipes - Get recipe recommendations
4. Shopping list - Generate shopping list
5. Clear pantry - Clear all inventory
6. Exit

### Command-Line Interface

You can also use individual commands:

#### Scan a photo to detect ingredients:
```bash
python3 mealai.py --scan path/to/fridge_photo.jpg
```

#### View your current pantry:
```bash
python3 mealai.py --pantry
```

#### Get recipe suggestions:
```bash
python3 mealai.py --recipes
```

#### Generate a shopping list:
```bash
python3 mealai.py --shopping
```

#### Clear pantry inventory:
```bash
python3 mealai.py --clear
```

## Example

Try the app with the sample image:

```bash
python3 mealai.py --scan examples/sample_fridge.jpg
python3 mealai.py --recipes
python3 mealai.py --shopping
```

## Project Structure

```
MealAI/
├── mealai.py              # Main CLI application
├── src/
│   └── mealai/
│       ├── __init__.py    # Package initialization
│       ├── detector.py    # Ingredient detection module
│       ├── pantry.py      # Pantry management module
│       ├── recipes.py     # Recipe suggestion engine
│       └── shopping.py    # Shopping list generator
├── tests/
│   └── test_mealai.py     # Unit tests
├── data/                  # Data storage (created automatically)
│   ├── pantry.json        # Pantry inventory
│   └── recipes.json       # Recipe database
├── examples/              # Example images
│   └── sample_fridge.jpg  # Sample fridge photo
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## How It Works

### 1. Image Detection
The app uses computer vision (OpenCV) to analyze images:
- Converts images to HSV color space for better color detection
- Identifies color regions that correspond to common ingredients
- Returns detected ingredients with confidence scores

### 2. Pantry Management
- Stores inventory in JSON format for persistence
- Tracks ingredient quantities, categories, and detection confidence
- Automatically updates when new ingredients are detected

### 3. Recipe Matching
- Compares available ingredients with recipe requirements
- Calculates match percentages
- Prioritizes recipes you can make with current ingredients

### 4. Shopping List Generation
- Identifies missing ingredients for selected recipes
- Consolidates duplicate items across multiple recipes
- Organizes items by grocery store category

## Running Tests

Run the unit tests to verify functionality:

```bash
python3 -m pytest tests/test_mealai.py -v
```

Or using unittest:

```bash
python3 -m unittest tests/test_mealai.py -v
```

## Development

### Adding New Recipes

Recipes are stored in `data/recipes.json`. You can add new recipes directly to this file or use the RecipeSuggester API:

```python
from mealai.recipes import RecipeSuggester

suggester = RecipeSuggester()
suggester.add_recipe({
    "name": "My Custom Recipe",
    "ingredients": ["ingredient1", "ingredient2"],
    "optional_ingredients": ["ingredient3"],
    "prep_time": 30,
    "difficulty": "medium",
    "instructions": "Step-by-step instructions..."
})
```

### Improving Detection

The current implementation uses basic color detection. For production use, consider:
- Training a custom deep learning model
- Integrating with cloud vision APIs (Google Vision, AWS Rekognition)
- Using pre-trained models like YOLO or ResNet for object detection

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Future Enhancements

- 🎯 Train custom ML model for better ingredient detection
- 📱 Mobile app with camera integration
- 🔔 Expiration date tracking and notifications
- 🌐 Integration with online grocery stores
- 👥 Meal planning and family sharing features
- 📊 Nutritional information and dietary restrictions
- 🗣️ Voice-controlled interface
