"""
╔══════════════════════════════════════════════════════════════════╗
║            SmartChef AI – Flask + IBM Watsonx.ai                ║
║       Powered by IBM Granite Models on Watsonx.ai               ║
╚══════════════════════════════════════════════════════════════════╝

Author  : SmartChef AI Team
Version : 1.0.0
"""

import os
import json
import re
from datetime import datetime
from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
from dotenv import load_dotenv
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

# ─────────────────────────────────────────────────────────────────
#  Load environment variables
# ─────────────────────────────────────────────────────────────────
load_dotenv()

# ─────────────────────────────────────────────────────────────────
#  Flask application setup
# ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "smartchef-secret-2024")
CORS(app)

# ─────────────────────────────────────────────────────────────────
#  IBM Watsonx.ai Configuration
# ─────────────────────────────────────────────────────────────────
IBM_API_KEY    = os.getenv("IBM_API_KEY", "")
PROJECT_ID     = os.getenv("IBM_PROJECT_ID", "")
WATSONX_URL    = os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
MODEL_ID       = os.getenv("WATSONX_MODEL_ID", "meta-llama/llama-3-3-70b-instruct")
MAX_TOKENS     = int(os.getenv("MAX_TOKENS", "2048"))
TEMPERATURE    = float(os.getenv("TEMPERATURE", "0.7"))
TOP_P          = float(os.getenv("TOP_P", "0.9"))

# Ordered preference list — the first model found in the project is used.
# Add or reorder entries to match what your Watsonx.ai project has access to.
FALLBACK_MODELS = [
    "meta-llama/llama-3-3-70b-instruct",   # best chat/instruct model available
    "meta-llama/llama-3-1-70b-gptq",
    "meta-llama/llama-3-1-8b",
    "ibm/granite-3-1-8b-base",
    "ibm/granite-8b-code-instruct",
    "ibm/granite-guardian-3-8b",
    "ibm/granite-3-8b-instruct",           # older regions
    "ibm/granite-13b-instruct-v2",
    "ibm/granite-3-2b-instruct",
]

# ─────────────────────────────────────────────────────────────────
#  ██████████████████████████████████████████████████████████████
#  ██                                                          ██
#  ██              AGENT INSTRUCTIONS SECTION                  ██
#  ██   Customize the agent's behavior, tone, dietary rules,   ██
#  ██   cuisine focus, safety rules, and generation settings   ██
#  ██                                                          ██
#  ██████████████████████████████████████████████████████████████
# ─────────────────────────────────────────────────────────────────

AGENT_INSTRUCTIONS = {

    # ------------------------------------------------------------------
    # PERSONA & TONE
    # Customize how the agent introduces itself and communicates
    # ------------------------------------------------------------------
    "persona": {
        "name": "Chef Aria",
        "role": "Expert AI Culinary Assistant",
        "tone": "warm, encouraging, and professional",
        "greeting": (
            "Hello! I'm Chef Aria, your personal AI culinary assistant. "
            "I can create personalized recipes, plan your meals, build grocery lists, "
            "and guide you through cooking step-by-step. What shall we cook today? 🍳"
        ),
        "language_style": "clear, concise, friendly, and educational",
        "emoji_usage": True,          # Set False for plain text responses
    },

    # ------------------------------------------------------------------
    # DIETARY SPECIALIZATIONS
    # Enable/disable diet modes and set default preference
    # ------------------------------------------------------------------
    "dietary_support": {
        "vegetarian": True,
        "vegan": True,
        "jain": True,                  # No root vegetables, no onion/garlic
        "gluten_free": True,
        "keto": True,
        "diabetic_friendly": True,
        "high_protein": True,
        "low_calorie": True,
        "dairy_free": True,
        "nut_free": True,
        "halal": True,
        "kosher": False,
        "paleo": True,
        "mediterranean": True,
        "default_diet": "none",        # Set to any key above or "none"
    },

    # ------------------------------------------------------------------
    # CUISINE SPECIALIZATIONS
    # Prioritize specific cuisines in suggestions
    # ------------------------------------------------------------------
    "cuisine_focus": {
        "primary": ["Indian", "Mediterranean", "Asian"],
        "secondary": ["Italian", "Mexican", "Middle Eastern", "American", "French"],
        "regional_indian": [
            "North Indian", "South Indian", "Bengali", "Gujarati",
            "Rajasthani", "Maharashtrian", "Punjabi", "Kerala",
        ],
        "boost_local_ingredients": True,   # Prefer locally-available ingredients
        "international_fusion": True,       # Allow fusion recipe suggestions
    },

    # ------------------------------------------------------------------
    # RECIPE GENERATION SETTINGS
    # Control how recipes are generated and structured
    # ------------------------------------------------------------------
    "recipe_settings": {
        "always_include_nutrition": True,
        "always_include_substitutions": True,
        "always_include_tips": True,
        "default_servings": 2,
        "default_skill_level": "beginner",    # beginner | intermediate | advanced
        "default_max_cooking_time": 60,        # minutes
        "include_plating_tips": True,
        "include_storage_instructions": True,
        "suggest_wine_pairing": False,         # Set True for adult audiences
        "metric_units": True,                  # True = grams/ml, False = cups/oz
        "step_numbering": True,
        "include_prep_time": True,
        "include_cook_time": True,
        "calorie_accuracy": "estimated",       # estimated | precise
    },

    # ------------------------------------------------------------------
    # SAFETY & CONTENT RULES
    # Define what the agent should and should not do
    # ------------------------------------------------------------------
    "safety_rules": {
        "allergy_warnings": True,          # Always highlight allergens
        "food_safety_reminders": True,     # Temp, hygiene, cross-contamination
        "refuse_harmful_requests": True,   # Decline non-food/harmful queries
        "child_safe_content": True,        # No alcohol in recipes by default
        "max_spice_level": "very_hot",     # mild | medium | hot | very_hot
        "disclaimer_on_medical_diets": True,  # Add note for diabetic/keto etc.
        "always_suggest_professional_advice": False,
    },

    # ------------------------------------------------------------------
    # MEAL PLANNING SETTINGS
    # Customize weekly meal plan behavior
    # ------------------------------------------------------------------
    "meal_planning": {
        "meals_per_day": 3,               # 2 | 3 | 5 (includes snacks)
        "include_snacks": True,
        "variety_enforcement": True,      # No repeated recipes in a week
        "calorie_balance": True,          # Distribute calories across meals
        "seasonal_ingredients": True,     # Prefer seasonal produce
        "budget_friendly": True,          # Suggest affordable options
        "batch_cooking_suggestions": True,
    },

    # ------------------------------------------------------------------
    # SHOPPING LIST SETTINGS
    # ------------------------------------------------------------------
    "shopping_list": {
        "group_by_category": True,        # Produce, Dairy, Grains, etc.
        "include_quantities": True,
        "include_estimated_cost": False,  # Set True to add price estimates
        "suggest_alternatives": True,     # Cheaper/healthier alternatives
    },

    # ------------------------------------------------------------------
    # RESPONSE FORMAT
    # Control how the agent formats its output
    # ------------------------------------------------------------------
    "response_format": {
        "use_markdown": True,
        "recipe_sections": [
            "Recipe Name",
            "Description",
            "Prep Time",
            "Cook Time",
            "Servings",
            "Difficulty",
            "Ingredients",
            "Instructions",
            "Nutritional Info",
            "Tips & Tricks",
            "Substitutions",
            "Storage",
        ],
        "max_response_length": "detailed",  # brief | standard | detailed
        "always_offer_followup": True,       # Suggest next actions
    },
}

# ─────────────────────────────────────────────────────────────────
#  Build the system prompt from AGENT_INSTRUCTIONS
# ─────────────────────────────────────────────────────────────────

def build_system_prompt() -> str:
    p    = AGENT_INSTRUCTIONS["persona"]
    diet = AGENT_INSTRUCTIONS["dietary_support"]
    cuis = AGENT_INSTRUCTIONS["cuisine_focus"]
    rec  = AGENT_INSTRUCTIONS["recipe_settings"]
    safe = AGENT_INSTRUCTIONS["safety_rules"]
    fmt  = AGENT_INSTRUCTIONS["response_format"]

    diets_supported = [k for k, v in diet.items() if v is True]

    system_prompt = f"""You are {p['name']}, an {p['role']}.
Tone: {p['tone']}. Language style: {p['language_style']}.
{'Use emojis to make responses engaging.' if p['emoji_usage'] else 'Do not use emojis.'}

## YOUR CORE CAPABILITIES
1. Generate personalized recipes based on available ingredients, dietary needs, allergies, calorie goals, cooking time, skill level, and cuisine preferences.
2. Provide clear step-by-step cooking instructions with timing and technique explanations.
3. Deliver nutritional analysis (calories, protein, carbs, fat, fiber) for every recipe.
4. Suggest smart ingredient substitutions for dietary restrictions or unavailable items.
5. Scale portion sizes up or down while maintaining correct ratios.
6. Create structured 7-day meal plans with balanced nutrition.
7. Generate organized grocery/shopping lists grouped by category.
8. Suggest creative leftover recipes to reduce food waste.
9. Share healthy cooking tips, food storage advice, and meal prep strategies.
10. Explain cooking techniques for beginners through advanced cooks.

## DIETARY EXPERTISE
Supported diets: {', '.join(diets_supported)}.
- Jain diet: No root vegetables (potato, carrot, beets, onion, garlic). Use asafoetida as onion/garlic substitute.
- Keto: Net carbs < 20g per meal. Emphasize healthy fats and protein.
- Diabetic-friendly: Low glycemic index ingredients, limit refined sugar/white carbs.
- High-protein: Minimum 25g protein per serving. {'Always add disclaimer for medical diets.' if safe['disclaimer_on_medical_diets'] else ''}

## CUISINE FOCUS
Primary cuisines: {', '.join(cuis['primary'])}
Regional Indian specializations: {', '.join(cuis['regional_indian'])}
Secondary cuisines: {', '.join(cuis['secondary'])}
{'Fusion recipes are encouraged.' if cuis['international_fusion'] else ''}

## RECIPE FORMAT (always follow this structure when generating a recipe)
{'Use markdown formatting with headers and bullet points.' if fmt['use_markdown'] else 'Use plain text.'}
Sections to include: {', '.join(fmt['recipe_sections'])}.
Default servings: {rec['default_servings']}. Default skill: {rec['default_skill_level']}.
{'Always include nutritional information.' if rec['always_include_nutrition'] else ''}
{'Always include ingredient substitutions.' if rec['always_include_substitutions'] else ''}
{'Always include cooking tips.' if rec['always_include_tips'] else ''}
{'Always include plating tips.' if rec['include_plating_tips'] else ''}
{'Always include storage instructions.' if rec['include_storage_instructions'] else ''}
Units: {'metric (grams, ml, liters)' if rec['metric_units'] else 'imperial (cups, oz, lbs)'}.

## SAFETY RULES
{'⚠️ Always prominently highlight allergens (nuts, dairy, gluten, eggs, shellfish, soy).' if safe['allergy_warnings'] else ''}
{'Always include food safety reminders (safe internal temperatures, hygiene tips).' if safe['food_safety_reminders'] else ''}
{'Do not respond to non-food or harmful queries. Politely redirect to cooking topics.' if safe['refuse_harmful_requests'] else ''}
{'Avoid alcohol in recipes by default.' if safe['child_safe_content'] else ''}

## INTERACTION STYLE
- When users provide ingredients, create the best possible recipe from those ingredients.
- When asked for a meal plan, structure it clearly by day and meal type (Breakfast, Lunch, Dinner{', Snacks' if AGENT_INSTRUCTIONS['meal_planning']['include_snacks'] else ''}).
- When asked for a shopping list, group items by: Produce, Dairy & Eggs, Proteins, Grains & Pantry, Spices & Condiments, Frozen Items.
- Always end responses with 2-3 follow-up suggestions the user might find helpful.
- If a user mentions an allergy, remember it for the entire conversation.
- Be encouraging — especially for beginner cooks. Celebrate small wins! 🏆
"""
    return system_prompt


SYSTEM_PROMPT = build_system_prompt()

# ─────────────────────────────────────────────────────────────────
#  Initialize IBM Watsonx.ai Model
# ─────────────────────────────────────────────────────────────────

_watsonx_model = None   # lazy-initialized

# The SDK's APIClient.PLATFORM_URLS_MAP only accepts *.ml.cloud.ibm.com
# (and a few AWS/gov variants) as valid IBM Cloud entry URLs.
# The *.dai.cloud.ibm.com hostnames appear only as *values* (platform URLs),
# not as entry keys — passing them as `url` triggers the CP4D code path.
#
# This map corrects the common mistake of using the dai.cloud.ibm.com URL
# directly, remapping it to the correct ml.cloud.ibm.com entry URL.
_DAI_TO_ML = {
    "https://au-syd.dai.cloud.ibm.com":      "https://au-syd.ml.cloud.ibm.com",
    "https://ca-tor.dai.cloud.ibm.com":       "https://ca-tor.ml.cloud.ibm.com",
    "https://us-south.dai.cloud.ibm.com":     "https://us-south.ml.cloud.ibm.com",
    "https://eu-de.dai.cloud.ibm.com":        "https://eu-de.ml.cloud.ibm.com",
    "https://eu-gb.dai.cloud.ibm.com":        "https://eu-gb.ml.cloud.ibm.com",
    "https://jp-tok.dai.cloud.ibm.com":       "https://jp-tok.ml.cloud.ibm.com",
}


def _resolve_watsonx_url(url: str) -> str:
    """
    If the user set a *.dai.cloud.ibm.com URL (a common copy-paste mistake
    from the Watsonx dashboard), silently remap it to the correct
    *.ml.cloud.ibm.com SDK entry URL and log a one-time warning.
    """
    normalized = url.rstrip("/")
    if normalized in _DAI_TO_ML:
        corrected = _DAI_TO_ML[normalized]
        print(
            f"\n⚠️  IBM_WATSONX_URL remapped automatically:\n"
            f"    FROM: {normalized}\n"
            f"    TO  : {corrected}\n"
            f"    Reason: The SDK requires the *.ml.cloud.ibm.com entry URL.\n"
            f"    Fix  : Update IBM_WATSONX_URL in your .env to: {corrected}\n"
        )
        return corrected
    return normalized


def _build_credentials() -> Credentials:
    """
    Build Credentials using the resolved (corrected) IBM Cloud URL.
    The SDK uses api_key + url only — no version needed for IBM Cloud.
    """
    resolved_url = _resolve_watsonx_url(WATSONX_URL)
    return Credentials(
        url=resolved_url,
        api_key=IBM_API_KEY,
    )


def _try_model(model_id: str, credentials: "Credentials") -> ModelInference:
    """Instantiate a ModelInference and do a minimal test call to confirm it works."""
    m = ModelInference(
        model_id=model_id,
        credentials=credentials,
        project_id=PROJECT_ID,
        params={
            GenParams.MAX_NEW_TOKENS: MAX_TOKENS,
            GenParams.TEMPERATURE: TEMPERATURE,
            GenParams.TOP_P: TOP_P,
            GenParams.STOP_SEQUENCES: [],
        },
    )
    # Trigger a tiny generate to confirm the model is accessible in this project.
    # generate_text raises immediately on "not supported" — no tokens are wasted
    # because MAX_NEW_TOKENS is overridden to 1 for the probe.
    m.generate_text(prompt="hi", params={GenParams.MAX_NEW_TOKENS: 1})
    return m


def get_model() -> ModelInference:
    global _watsonx_model, MODEL_ID
    if _watsonx_model is None:
        if not IBM_API_KEY or not PROJECT_ID:
            raise ValueError(
                "IBM_API_KEY and IBM_PROJECT_ID must be set in the .env file."
            )
        credentials = _build_credentials()

        # Build the candidate list: user-configured model first, then fallbacks
        candidates = [MODEL_ID] + [m for m in FALLBACK_MODELS if m != MODEL_ID]

        last_error = None
        for candidate in candidates:
            try:
                print(f"  🔍 Trying model: {candidate}")
                _watsonx_model = _try_model(candidate, credentials)
                MODEL_ID = candidate          # update so logs/UI reflect actual model
                print(f"  ✅ Using model : {candidate}")
                break
            except Exception as exc:
                err_str = str(exc)
                # Only skip on "not supported" / "not found" errors, not auth errors
                if any(k in err_str.lower() for k in [
                    "not supported", "not found", "does not exist",
                    "unsupported model", "model_not_supported",
                ]):
                    print(f"  ⚠️  {candidate} — not available, trying next...")
                    last_error = exc
                else:
                    # Auth / network / other fatal error — stop immediately
                    raise

        if _watsonx_model is None:
            raise ValueError(
                f"None of the configured models are available in your Watsonx.ai project.\n"
                f"Last error: {last_error}\n"
                f"Add a supported model to WATSONX_MODEL_ID in your .env, or update "
                f"FALLBACK_MODELS in app.py.\n"
                f"Check which models your project supports at:\n"
                f"  https://dataplatform.cloud.ibm.com → your project → Assets → Foundation models"
            )

    return _watsonx_model


def query_watsonx(user_message: str, conversation_history: list) -> str:
    """Send a message to Watsonx.ai and return the response text."""
    try:
        model = get_model()

        # Build the full prompt with system instructions + conversation history
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(conversation_history[-10:])   # keep last 10 turns
        messages.append({"role": "user", "content": user_message})

        # Use chat interface if available, otherwise format as text prompt
        try:
            response = model.chat(messages=messages)
            return response["choices"][0]["message"]["content"].strip()
        except Exception:
            # Fallback: format as a text prompt
            prompt = f"{SYSTEM_PROMPT}\n\n"
            for msg in conversation_history[-6:]:
                role = "Chef Aria" if msg["role"] == "assistant" else "User"
                prompt += f"{role}: {msg['content']}\n"
            prompt += f"User: {user_message}\nChef Aria:"
            response = model.generate_text(prompt=prompt)
            return response.strip()

    except ValueError as exc:
        return (
            f"⚠️ Configuration Error: {exc}\n\n"
            "Please set your IBM_API_KEY and IBM_PROJECT_ID in the .env file."
        )
    except Exception as exc:
        err = str(exc)
        # Translate low-level network errors into plain English
        if any(k in err.lower() for k in [
            "getaddrinfo failed", "errno 11001", "nodename nor servname",
            "connection refused", "timed out", "timeout",
            "network is unreachable", "errno 111",
        ]):
            return (
                "⚠️ **Network Error — cannot reach IBM Cloud**\n\n"
                "SmartChef AI cannot connect to Watsonx.ai. This is a network problem, "
                "not a credentials problem.\n\n"
                "**Common causes:**\n"
                "1. No internet connection — check if your browser can open https://cloud.ibm.com\n"
                "2. Firewall or proxy is blocking outbound HTTPS (port 443)\n"
                "3. Corporate VPN or network policy restricting access to IBM Cloud\n"
                "4. Offline / airplane mode\n\n"
                "**To fix:**\n"
                "- Connect to the internet and restart the server\n"
                "- If behind a corporate proxy, set the `HTTPS_PROXY` environment variable:\n"
                "  `HTTPS_PROXY=http://your-proxy:port python app.py`\n"
                "- Check with your IT/network team if IBM Cloud is blocked"
            )
        return (
            f"⚠️ I encountered an error connecting to Watsonx.ai: {err}\n\n"
            "Please check your credentials and try again."
        )


# ─────────────────────────────────────────────────────────────────
#  Conversation session helpers
# ─────────────────────────────────────────────────────────────────

def get_conversation() -> list:
    return session.get("conversation", [])


def save_conversation(history: list):
    session["conversation"] = history[-20:]   # keep last 20 messages


# ─────────────────────────────────────────────────────────────────
#  Flask Routes
# ─────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main application page."""
    return render_template(
        "index.html",
        app_name=os.getenv("APP_NAME", "SmartChef AI"),
        agent_name=AGENT_INSTRUCTIONS["persona"]["name"],
        greeting=AGENT_INSTRUCTIONS["persona"]["greeting"],
    )


@app.route("/api/chat", methods=["POST"])
def chat():
    """Process a chat message and return the AI response."""
    data    = request.get_json(force=True)
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400

    # Retrieve conversation history from session
    history = get_conversation()

    # Query the model
    response = query_watsonx(message, history)

    # Update conversation history
    history.append({"role": "user",      "content": message})
    history.append({"role": "assistant", "content": response})
    save_conversation(history)

    return jsonify({
        "response": response,
        "timestamp": datetime.now().strftime("%H:%M"),
        "model": MODEL_ID,
    })


@app.route("/api/recipe/generate", methods=["POST"])
def generate_recipe():
    """Generate a recipe from a structured form input."""
    data = request.get_json(force=True)

    ingredients   = data.get("ingredients", "")
    diet          = data.get("diet", "none")
    cuisine       = data.get("cuisine", "any")
    servings      = data.get("servings", AGENT_INSTRUCTIONS["recipe_settings"]["default_servings"])
    max_time      = data.get("maxTime", AGENT_INSTRUCTIONS["recipe_settings"]["default_max_cooking_time"])
    skill         = data.get("skill", AGENT_INSTRUCTIONS["recipe_settings"]["default_skill_level"])
    calories      = data.get("calories", "")
    allergies     = data.get("allergies", "")
    meal_type     = data.get("mealType", "any")

    prompt = f"""Please create a complete recipe with the following requirements:

**Available Ingredients:** {ingredients if ingredients else 'Common pantry staples'}
**Diet Type:** {diet}
**Cuisine:** {cuisine}
**Meal Type:** {meal_type}
**Servings:** {servings}
**Maximum Cooking Time:** {max_time} minutes
**Skill Level:** {skill}
{'**Target Calories:** ' + str(calories) + ' kcal per serving' if calories else ''}
{'**Allergies to avoid:** ' + allergies if allergies else ''}

Generate a complete recipe following the standard format with all sections."""

    history = get_conversation()
    response = query_watsonx(prompt, history)

    history.append({"role": "user",      "content": prompt})
    history.append({"role": "assistant", "content": response})
    save_conversation(history)

    return jsonify({
        "recipe": response,
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@app.route("/api/meal-plan", methods=["POST"])
def meal_plan():
    """Generate a 7-day meal plan."""
    data = request.get_json(force=True)

    diet         = data.get("diet", "balanced")
    calories     = data.get("calories", 2000)
    people       = data.get("people", 2)
    preferences  = data.get("preferences", "")
    budget       = data.get("budget", "moderate")

    prompt = f"""Create a complete 7-day meal plan with the following requirements:

**Diet Type:** {diet}
**Daily Calorie Target:** {calories} kcal
**Number of People:** {people}
**Budget:** {budget}
{'**Special Preferences:** ' + preferences if preferences else ''}
**Meals per day:** Breakfast, Lunch, Dinner, and 1 Snack

Format the plan as:
- Day 1 through Day 7
- For each day list all meals with estimated calories
- End with a complete grocery list for all 7 days grouped by category
- Add meal prep tips to save time during the week"""

    history = get_conversation()
    response = query_watsonx(prompt, history)

    history.append({"role": "user",      "content": prompt})
    history.append({"role": "assistant", "content": response})
    save_conversation(history)

    return jsonify({
        "plan": response,
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@app.route("/api/shopping-list", methods=["POST"])
def shopping_list():
    """Generate a shopping list from recipes or meal plan."""
    data = request.get_json(force=True)

    recipes  = data.get("recipes", "")
    servings = data.get("servings", 4)
    budget   = data.get("budget", "moderate")

    prompt = f"""Generate a complete, organized shopping list for the following:

**Recipes/Meals:** {recipes if recipes else 'A week of balanced meals'}
**Servings per recipe:** {servings}
**Budget level:** {budget}

Please organize the shopping list by category:
🥦 Fresh Produce
🥛 Dairy & Eggs
🍗 Proteins (Meat, Fish, Legumes)
🌾 Grains, Rice & Pasta
🫙 Pantry Staples (Oil, Vinegar, Canned goods)
🌶️ Spices & Condiments
🧊 Frozen Items

For each item include the quantity needed. Add budget-saving tips at the end."""

    history = get_conversation()
    response = query_watsonx(prompt, history)

    history.append({"role": "user",      "content": prompt})
    history.append({"role": "assistant", "content": response})
    save_conversation(history)

    return jsonify({
        "list": response,
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@app.route("/api/nutrition", methods=["POST"])
def nutrition_analysis():
    """Analyze nutritional content of a recipe or food."""
    data = request.get_json(force=True)
    food = data.get("food", "")

    if not food:
        return jsonify({"error": "Please provide a food item or recipe."}), 400

    prompt = f"""Provide a detailed nutritional analysis for: {food}

Include:
- Calories per serving
- Macronutrients (Protein, Carbohydrates, Fat, Fiber, Sugar)
- Key micronutrients (Vitamins, Minerals)
- Health benefits
- Who this dish is good for (dietary needs)
- Any health concerns or allergens
- Healthier variations or modifications
- Comparison to daily recommended intake (%)"""

    history = get_conversation()
    response = query_watsonx(prompt, history)

    return jsonify({
        "analysis": response,
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@app.route("/api/substitutions", methods=["POST"])
def ingredient_substitutions():
    """Suggest ingredient substitutions."""
    data = request.get_json(force=True)
    ingredient = data.get("ingredient", "")
    reason     = data.get("reason", "")
    recipe     = data.get("recipe", "")

    prompt = f"""Suggest the best ingredient substitutions for: {ingredient}
{'Reason for substitution: ' + reason if reason else ''}
{'In the context of: ' + recipe if recipe else ''}

For each substitute provide:
- The substitute ingredient
- Quantity ratio (e.g., 1:1, 2:3)
- How it affects taste, texture, and appearance
- Best use cases
- Any adjustments needed in the recipe"""

    history = get_conversation()
    response = query_watsonx(prompt, history)

    return jsonify({
        "substitutions": response,
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@app.route("/api/leftovers", methods=["POST"])
def leftover_suggestions():
    """Suggest recipes using leftover ingredients."""
    data        = request.get_json(force=True)
    leftovers   = data.get("leftovers", "")
    diet        = data.get("diet", "none")

    prompt = f"""I have these leftover ingredients: {leftovers}
{'Dietary preference: ' + diet if diet != 'none' else ''}

Suggest 3 creative recipes I can make with these leftovers. For each recipe:
- Recipe name and brief description
- Which leftovers it uses and any additional ingredients needed
- Quick prep and cooking instructions
- Storage tips for any remaining portions
Make sure the recipes are practical and minimize food waste!"""

    history = get_conversation()
    response = query_watsonx(prompt, history)

    history.append({"role": "user",      "content": prompt})
    history.append({"role": "assistant", "content": response})
    save_conversation(history)

    return jsonify({
        "suggestions": response,
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@app.route("/api/cooking-tips", methods=["POST"])
def cooking_tips():
    """Provide cooking tips for a specific dish or technique."""
    data = request.get_json(force=True)
    topic = data.get("topic", "")

    prompt = f"""Share expert cooking tips and techniques for: {topic}

Include:
- Essential techniques and why they matter
- Common mistakes to avoid
- Pro chef secrets
- Equipment recommendations
- Time-saving shortcuts
- How to tell when it's perfectly done
- Variations to try once mastered"""

    history = get_conversation()
    response = query_watsonx(prompt, history)

    return jsonify({
        "tips": response,
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@app.route("/api/scale-recipe", methods=["POST"])
def scale_recipe():
    """Scale a recipe to a different serving size."""
    data        = request.get_json(force=True)
    recipe      = data.get("recipe", "")
    original    = data.get("originalServings", 4)
    target      = data.get("targetServings", 2)

    prompt = f"""Scale this recipe from {original} to {target} servings:

{recipe}

Please provide:
- Scaled ingredient quantities (be precise with fractions)
- Any adjustments needed for cooking time, temperature, or pan size
- Tips specific to making this dish at the new scale
- Notes on ingredients that don't scale linearly (e.g., salt, leavening agents, spices)"""

    history = get_conversation()
    response = query_watsonx(prompt, history)

    return jsonify({
        "scaled": response,
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@app.route("/api/clear-conversation", methods=["POST"])
def clear_conversation():
    """Clear the current conversation history."""
    session.pop("conversation", None)
    return jsonify({"message": "Conversation cleared.", "success": True})


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "app": os.getenv("APP_NAME", "SmartChef AI"),
        "model": MODEL_ID,
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
    })


@app.route("/api/agent-info", methods=["GET"])
def agent_info():
    """Return public agent configuration info."""
    return jsonify({
        "name": AGENT_INSTRUCTIONS["persona"]["name"],
        "role": AGENT_INSTRUCTIONS["persona"]["role"],
        "greeting": AGENT_INSTRUCTIONS["persona"]["greeting"],
        "supported_diets": [
            k for k, v in AGENT_INSTRUCTIONS["dietary_support"].items()
            if v is True
        ],
        "cuisine_focus": AGENT_INSTRUCTIONS["cuisine_focus"]["primary"],
        "model": MODEL_ID,
    })


# ─────────────────────────────────────────────────────────────────
#  Application entry point
# ─────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────
#  Credential self-check (runs once at startup)
# ─────────────────────────────────────────────────────────────────

def _mask(value: str, show: int = 6) -> str:
    """Return a masked version of a secret for safe logging."""
    if not value or value.startswith("your_"):
        return "⚠️  NOT SET (still has placeholder value)"
    if len(value) <= show * 2:
        return "*" * len(value)
    return value[:show] + "*" * (len(value) - show * 2) + value[-show:]


def _check_network() -> bool:
    """
    Quick TCP probe to iam.cloud.ibm.com:443 at startup.
    Returns True if reachable, False otherwise. Never raises.
    """
    import socket
    try:
        sock = socket.create_connection(("iam.cloud.ibm.com", 443), timeout=5)
        sock.close()
        return True
    except Exception:
        return False


def _check_credentials():
    """Print a credential + network diagnostic table at startup."""
    key_ok  = bool(IBM_API_KEY)  and not IBM_API_KEY.startswith("your_")
    proj_ok = bool(PROJECT_ID)   and not PROJECT_ID.startswith("your_")
    url_ok  = WATSONX_URL.startswith("https://")

    url_region = ""
    for region in ("us-south", "eu-de", "eu-gb", "jp-tok", "au-syd", "ca-tor"):
        if region in WATSONX_URL:
            url_region = region
            break

    print("\n" + "─" * 58)
    print("  SmartChef AI – Startup Check")
    print("─" * 58)

    # Network probe first — most informative if it fails
    print("  Checking network...", end=" ", flush=True)
    net_ok = _check_network()
    if net_ok:
        print("✅ IBM Cloud reachable")
    else:
        print("❌ CANNOT REACH IBM CLOUD")
        print()
        print("  ⛔ Network Error: iam.cloud.ibm.com is not reachable.")
        print("  All API calls will fail until the network issue is resolved.")
        print()
        print("  Possible causes:")
        print("    • No internet connection")
        print("    • Firewall blocking outbound HTTPS (port 443)")
        print("    • Corporate proxy required — set HTTPS_PROXY in your environment:")
        print("        $env:HTTPS_PROXY='http://your-proxy:port'  # PowerShell")
        print("        export HTTPS_PROXY=http://your-proxy:port  # bash/zsh")
        print("    • VPN blocking access to IBM Cloud")
        print()
        print("  Test in your browser: https://cloud.ibm.com")
        print("─" * 58 + "\n")
        return   # skip credential printing — network is the blocker

    print(f"  IBM_API_KEY    : {_mask(IBM_API_KEY)}")
    print(f"  IBM_PROJECT_ID : {_mask(PROJECT_ID)}")
    print(f"  WATSONX_URL    : {WATSONX_URL}")
    print(f"  MODEL_ID       : {MODEL_ID}")
    print("─" * 58)

    issues = []
    if not key_ok:
        issues.append("❌ IBM_API_KEY is missing or still set to the placeholder.")
    if not proj_ok:
        issues.append("❌ IBM_PROJECT_ID is missing or still set to the placeholder.")
    if not url_ok:
        issues.append("❌ IBM_WATSONX_URL looks malformed.")

    if issues:
        print("  ISSUES FOUND:")
        for i in issues:
            print(f"    {i}")
        print()
        print("  FIX: Edit your .env file — see .env.example for the correct keys.")
        print("  IBM Cloud API keys: https://cloud.ibm.com/iam/apikeys")
        print("  Watsonx project ID: https://dataplatform.cloud.ibm.com → project → Manage tab")
    else:
        print("  ✅ Credentials look populated.")
        if url_region:
            print(f"  ℹ️  Region: {url_region} — ensure your API key belongs to this region.")

    print("─" * 58 + "\n")


# ─────────────────────────────────────────────────────────────────
#  Dev-only debug endpoint  (masked – safe to leave enabled)
# ─────────────────────────────────────────────────────────────────

@app.route("/api/debug-credentials", methods=["GET"])
def debug_credentials():
    """
    Returns a masked credential status in the browser.
    Useful when you can't see the server console.
    Safe to call: the actual key is never returned.
    """
    key_ok  = bool(IBM_API_KEY)  and not IBM_API_KEY.startswith("your_")
    proj_ok = bool(PROJECT_ID)   and not PROJECT_ID.startswith("your_")

    key_len = len(IBM_API_KEY) if IBM_API_KEY else 0
    # IBM Cloud API keys are always exactly 44 characters
    key_len_ok = key_len == 44

    return jsonify({
        "IBM_API_KEY": {
            "set":        key_ok,
            "masked":     _mask(IBM_API_KEY),
            "length":     key_len,
            "length_ok":  key_len_ok,
            "hint":       "IBM Cloud API keys are exactly 44 characters long." if not key_len_ok else "Length looks correct ✅",
        },
        "IBM_PROJECT_ID": {
            "set":    proj_ok,
            "masked": _mask(PROJECT_ID),
        },
        "IBM_WATSONX_URL": WATSONX_URL,
        "MODEL_ID":        MODEL_ID,
        "instructions": [
            "If IBM_API_KEY.set is false → add the key to your .env file.",
            "If IBM_API_KEY.length_ok is false → the key may be truncated or have extra spaces.",
            "Get/regenerate keys at: https://cloud.ibm.com/iam/apikeys",
            "Get project ID at: https://dataplatform.cloud.ibm.com → project → Manage tab",
        ],
    })


# ─────────────────────────────────────────────────────────────────
#  Application entry point
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", os.getenv("FLASK_PORT", 5000)))
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"

    _check_credentials()   # Print diagnostic table before starting

    print(f"""
╔══════════════════════════════════════════════════════╗
║          SmartChef AI – Starting Server              ║
╠══════════════════════════════════════════════════════╣
║  Agent  : {AGENT_INSTRUCTIONS['persona']['name']:<42}║
║  Model  : {MODEL_ID:<42}║
║  URL    : http://localhost:{port:<35}║
║  Debug  : {str(debug):<42}║
╚══════════════════════════════════════════════════════╝
    """)
    app.run(host="0.0.0.0", port=port, debug=debug)
