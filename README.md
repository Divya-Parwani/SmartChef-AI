# 🔥 SmartChef AI
### AI-Powered Recipe Agent · Built with Flask + IBM Watsonx.ai + Granite Models

<p align="center">
  <img src="https://img.shields.io/badge/Flask-3.0-green?style=for-the-badge&logo=flask" />
  <img src="https://img.shields.io/badge/IBM%20Watsonx.ai-Granite-blue?style=for-the-badge&logo=ibm" />
  <img src="https://img.shields.io/badge/Bootstrap-5.3-purple?style=for-the-badge&logo=bootstrap" />
  <img src="https://img.shields.io/badge/Python-3.9+-yellow?style=for-the-badge&logo=python" />
</p>

---

## 📋 Table of Contents
- [Features](#-features)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [IBM Watsonx.ai Setup](#-ibm-watsonxai-setup)
- [Configuration (.env)](#-configuration-env)
- [Customizing the Agent](#-customizing-the-agent-agent_instructions)
- [API Reference](#-api-reference)
- [Deployment](#-deployment)
- [Troubleshooting](#-troubleshooting)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Chef Chat** | Conversational recipe assistant powered by IBM Granite |
| 🍳 **Recipe Generator** | Personalized recipes from your available ingredients |
| 📅 **Meal Planner** | 7-day meal plans with grocery list included |
| 🛒 **Smart Shopping List** | Categorized grocery lists for any meal set |
| 📊 **Nutrition Analyzer** | Detailed macros and micronutrients for any food |
| ♻️ **Leftover Chef** | 3 creative recipes from whatever's in your fridge |
| ⏱️ **Cooking Timer** | Multi-timer with quick presets for common dishes |
| 👤 **User Profile** | Save dietary preferences, allergies & cooking level |
| 🌗 **Dark / Light Mode** | System-aware theme switching |
| 📱 **Mobile Responsive** | Full-featured on any device |

### Dietary Support
`Vegetarian` · `Vegan` · `Jain` · `Gluten-Free` · `Keto` · `Diabetic-Friendly` · `High-Protein` · `Low-Calorie` · `Dairy-Free` · `Nut-Free` · `Halal` · `Paleo` · `Mediterranean`

### Cuisine Specializations
`North Indian` · `South Indian` · `Punjabi` · `Bengali` · `Gujarati` · `Rajasthani` · `Kerala` · `Italian` · `Mexican` · `Mediterranean` · `Thai` · `Chinese` · `Middle Eastern` · `French` · `Japanese`

---

## 📁 Project Structure

```
smartchef-ai/
├── app.py                   # Main Flask application + AGENT_INSTRUCTIONS
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
├── .env                     # Your actual credentials (never commit!)
├── templates/
│   └── index.html           # Full-featured single-page frontend
└── static/
    ├── css/
    │   └── style.css        # Custom styles (dark/light theme, animations)
    └── js/
        └── app.js           # Frontend logic (chat, timers, forms, etc.)
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- An IBM Cloud account
- An IBM Watsonx.ai project

### 1. Clone / Download the project
```bash
git clone <your-repo-url>
cd smartchef-ai
```

### 2. Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
```bash
cp .env.example .env
# Now edit .env with your IBM credentials (see below)
```

### 5. Run the app
```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 🔑 IBM Watsonx.ai Setup

### Step 1 — Create an IBM Cloud Account
1. Go to [cloud.ibm.com](https://cloud.ibm.com)
2. Sign up for a free account (Lite plan includes Watsonx.ai)

### Step 2 — Get your API Key
1. Click your profile icon → **Manage → Access (IAM)**
2. Go to **API keys** → **Create an IBM Cloud API key**
3. Copy the key and save it securely

### Step 3 — Create a Watsonx.ai Project
1. Go to [dataplatform.cloud.ibm.com](https://dataplatform.cloud.ibm.com)
2. Create a new **Project**
3. Under Project → **Manage** tab → copy the **Project ID**

### Step 4 — Enable Granite Models
1. In your Watsonx.ai project → **Assets** → **New Asset**
2. Search for `ibm/granite-3-8b-instruct` to confirm it's accessible
3. (Optional) Associate your Watson Machine Learning service if prompted

---

## ⚙️ Configuration (.env)

Edit your `.env` file with the following values:

```env
# Required — IBM Watsonx.ai credentials
IBM_API_KEY=uG7vhYcLTEYxTufXqnrr3H3qiRHuCdWbkCCplXYtvwWK
IBM_PROJECT_ID=46adb6c7-b107-4733-b0d0-08d20a4d3278
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com

# Flask settings
FLASK_SECRET_KEY=your-random-secret-key-here
FLASK_ENV=development
FLASK_DEBUG=True
FLASK_PORT=5000

# Model settings
WATSONX_MODEL_ID=ibm/granite-3-8b-instruct
MAX_TOKENS=2048
TEMPERATURE=0.7
TOP_P=0.9
```

**Available IBM Watsonx.ai regions:**
| Region | URL |
|--------|-----|
| US South (Dallas) | `https://us-south.ml.cloud.ibm.com` |
| EU Frankfurt | `https://eu-de.ml.cloud.ibm.com` |
| AP Tokyo | `https://jp-tok.ml.cloud.ibm.com` |
| London | `https://eu-gb.ml.cloud.ibm.com` |

---

## 🎛️ Customizing the Agent (`AGENT_INSTRUCTIONS`)

The `AGENT_INSTRUCTIONS` dictionary in `app.py` is your central control panel for customizing every aspect of the AI agent's behavior. No prompt engineering required!

```python
# app.py — around line 50
AGENT_INSTRUCTIONS = {
    "persona": { ... },        # Name, tone, greeting
    "dietary_support": { ... }, # Enable/disable diets
    "cuisine_focus": { ... },   # Primary cuisines
    "recipe_settings": { ... }, # Defaults, format
    "safety_rules": { ... },    # Content rules
    "meal_planning": { ... },   # Meal plan config
    "shopping_list": { ... },   # List settings
    "response_format": { ... }, # Output format
}
```

### Examples:

**Change the agent's persona:**
```python
"persona": {
    "name": "Chef Marco",
    "role": "Italian Culinary Expert",
    "tone": "passionate and precise",
    "greeting": "Ciao! I'm Chef Marco, your Italian cuisine specialist...",
    "emoji_usage": False,
}
```

**Focus on a specific diet:**
```python
"dietary_support": {
    ...
    "default_diet": "vegan",   # All recipes default to vegan
}
```

**Change cuisine focus:**
```python
"cuisine_focus": {
    "primary": ["Italian", "French", "Mediterranean"],
    "regional_indian": [],
}
```

**Adjust recipe defaults:**
```python
"recipe_settings": {
    "default_servings": 4,
    "default_skill_level": "intermediate",
    "default_max_cooking_time": 30,   # Quick meals only
    "metric_units": False,             # Use cups/oz
}
```

**Disable child-safety mode (for adult audiences):**
```python
"safety_rules": {
    "child_safe_content": False,
    "suggest_wine_pairing": True,    # Enable wine pairings
}
```

---

## 📡 API Reference

All endpoints accept and return JSON.

### `POST /api/chat`
General-purpose conversational chat.
```json
{ "message": "What can I make with chicken and spinach?" }
```

### `POST /api/recipe/generate`
Generate a structured recipe.
```json
{
  "ingredients": "chicken, tomatoes, garlic",
  "diet": "gluten_free",
  "cuisine": "Mediterranean",
  "mealType": "dinner",
  "servings": 4,
  "maxTime": 45,
  "skill": "intermediate",
  "calories": "600",
  "allergies": "dairy"
}
```

### `POST /api/meal-plan`
Generate a 7-day meal plan.
```json
{
  "diet": "vegetarian",
  "calories": 1800,
  "people": 2,
  "budget": "moderate",
  "preferences": "love spicy food"
}
```

### `POST /api/shopping-list`
Generate a shopping list.
```json
{
  "recipes": "Dal Makhani, Paneer Butter Masala, Jeera Rice",
  "servings": 4,
  "budget": "budget-friendly"
}
```

### `POST /api/nutrition`
Nutritional analysis.
```json
{ "food": "Butter Chicken with 2 cups basmati rice" }
```

### `POST /api/substitutions`
Ingredient substitutions.
```json
{
  "ingredient": "heavy cream",
  "reason": "vegan",
  "recipe": "pasta carbonara"
}
```

### `POST /api/leftovers`
Recipes from leftover ingredients.
```json
{
  "leftovers": "cooked rice, boiled eggs, leftover dal",
  "diet": "vegetarian"
}
```

### `POST /api/scale-recipe`
Scale recipe to different servings.
```json
{
  "recipe": "...recipe text...",
  "originalServings": 4,
  "targetServings": 10
}
```

### `GET /api/health`
Health check.

### `GET /api/agent-info`
Returns agent configuration.

### `POST /api/clear-conversation`
Clears the conversation history for the current session.

---

## 🌍 Deployment

### Option 1 — Gunicorn (Recommended for Production)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Option 2 — IBM Code Engine
```bash
# Build container
docker build -t smartchef-ai .
docker tag smartchef-ai icr.io/<your-namespace>/smartchef-ai
docker push icr.io/<your-namespace>/smartchef-ai

# Deploy to IBM Code Engine via console or CLI
ibmcloud ce application create \
  --name smartchef-ai \
  --image icr.io/<namespace>/smartchef-ai \
  --port 5000 \
  --env-from-secret smartchef-secrets
```

### Option 3 — Docker
Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

```bash
docker build -t smartchef-ai .
docker run -p 5000:5000 --env-file .env smartchef-ai
```

### Option 4 — Railway / Render / Heroku
1. Push your code to GitHub
2. Connect the repo to Railway/Render
3. Set environment variables from `.env` in the dashboard
4. Deploy!

---

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| `IBM_API_KEY not set` | Ensure `.env` file exists and has your key |
| `401 Unauthorized` | API key is invalid or expired — regenerate it |
| `Project not found` | Double-check your `IBM_PROJECT_ID` |
| `Model not available` | Your Watsonx project must have WML service associated |
| `Connection error in UI` | Ensure Flask server is running on port 5000 |
| Slow responses | Normal for first request (cold start); subsequent requests are faster |
| Dark mode not saving | Browser localStorage must be enabled |

### Check server logs
```bash
python app.py  # Logs appear in terminal
```

### Test the API directly
```bash
# Health check
curl http://localhost:5000/api/health

# Agent info
curl http://localhost:5000/api/agent-info

# Chat test
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Give me a quick pasta recipe"}'
```

---

## 📄 License
MIT License — see LICENSE file.

---

## 🙏 Acknowledgements
- [IBM Watsonx.ai](https://www.ibm.com/products/watsonx-ai) — AI model infrastructure
- [IBM Granite](https://www.ibm.com/granite) — Foundation language models
- [Flask](https://flask.palletsprojects.com/) — Python web framework
- [Bootstrap 5](https://getbootstrap.com/) — UI framework

---

<p align="center">Made with ❤️ using IBM Watsonx.ai + Granite</p>
