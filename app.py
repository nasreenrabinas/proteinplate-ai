
import streamlit as st
import json
import re
import html
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

load_dotenv()

st.set_page_config(
    page_title="ProteinPlate AI",
    page_icon="🥑",
    layout="wide"
)

# Colourful design
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #effff4, #fff5e9, #f4efff);
}
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
}
.hero {
    background: linear-gradient(120deg, #075b46, #15966e, #55b88a);
    padding: 35px;
    border-radius: 22px;
    text-align: center;
    color: white;
}
.hero h1 {
    color: white;
    font-size: 44px;
}
.hero p {
    color: white;
    font-size: 19px;
}
.meal-card {
    background: white;
    padding: 24px;
    border-radius: 18px;
    border: 1px solid #d9eadf;
    box-shadow: 0 5px 15px rgba(0,0,0,0.07);
    margin-bottom: 18px;
}
.meal-name {
    color: #075b46;
    font-size: 25px;
    font-weight: bold;
}
.nutrition {
    background: #e9f8ef;
    color: #075b46;
    padding: 13px;
    border-radius: 12px;
    font-size: 18px;
    font-weight: bold;
    margin-top: 15px;
}
.stButton button {
    background: linear-gradient(90deg, #087653, #21a477);
    color: white;
    border-radius: 12px;
    min-height: 50px;
    font-size: 18px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="hero">
    <h1>🥑 ProteinPlate AI</h1>
    <p>Smart Breakfast & Fitness Assistant</p>
    <p>Healthy food • Ingredients • Protein • Calories</p>
</div>
""", unsafe_allow_html=True)

st.write("")
st.subheader("✨ Build Your Breakfast Plan")

col1, col2 = st.columns(2)

with col1:
    cuisine = st.selectbox(
        "🍽️ Cuisine preference",
        ["South Indian", "North Indian", "International", "Any cuisine"]
    )

    food_preference = st.selectbox(
        "🥗 Food preference",
        ["Vegetarian", "Vegan"]
    )

with col2:
    cooking_time = st.selectbox(
        "⏰ Preparation time",
        ["Under 15 minutes", "Under 30 minutes", "Under 45 minutes", "Any time"]
    )

    fitness_goal = st.selectbox(
        "💪 Breakfast goal",
        ["High protein", "Balanced nutrition", "Light breakfast"]
    )

protein_goal = st.select_slider(
    "🎯 Preferred protein per serving",
    options=[10, 15, 20, 25, 30],
    value=20,
    format_func=lambda x: f"{x} g"
)

st.info("Generate five breakfast ideas with ingredients and cooking instructions.")

# Generate ideas
if st.button("✨ Generate My 5 Breakfast Ideas", use_container_width=True):

    with st.spinner("🤖 Preparing your personalized breakfast plan..."):

        try:
            llm = ChatAnthropic(
                model="claude-haiku-4-5-20251001",
                temperature=0.4
            )

            prompt = f"""
You are a helpful breakfast and nutrition assistant.

Generate exactly 5 healthy breakfast ideas.

User preferences:
Cuisine: {cuisine}
Food preference: {food_preference}
Preparation time: {cooking_time}
Fitness goal: {fitness_goal}
Preferred protein target: approximately {protein_goal} grams per serving.

For EACH breakfast provide:
1. A creative dish name.
2. A short description.
3. Ingredients with quantities for ONE serving.
4. Simple step-by-step preparation instructions.
5. Estimated protein in grams per serving.
6. Estimated calories in kcal per serving.
7. Estimated preparation time in minutes.

Nutrition rules:
- Use realistic ingredient quantities.
- Use affordable, practical ingredients.
- Respect vegetarian or vegan preference.
- Include suitable protein sources.
- Nutrition values are estimates, not exact measurements.

Return ONLY valid JSON in this exact structure:

{{
  "ideas": [
    {{
      "name": "Breakfast name",
      "description": "Short description",
      "ingredients": [
        "Ingredient 1 - quantity",
        "Ingredient 2 - quantity"
      ],
      "preparation": [
        "Step 1",
        "Step 2",
        "Step 3"
      ],
      "serving": "One serving",
      "protein_g": 15,
      "calories_kcal": 300,
      "prep_time": 15
    }}
  ]
}}

Return exactly five breakfast objects.
Do not add Markdown or text outside the JSON.
"""

            response = llm.invoke(prompt)
            raw_result = response.content

            # Find JSON in the AI response
            match = re.search(r"\{.*\}", raw_result, re.DOTALL)

            if not match:
                raise ValueError("Could not read the AI response. Please try again.")

            data = json.loads(match.group())
            ideas = data["ideas"]

            if len(ideas) != 5:
                raise ValueError("The AI did not return exactly five ideas. Please try again.")

            st.session_state["ideas"] = ideas

        except Exception as e:
            st.error("Something went wrong while generating ideas.")
            st.caption(str(e))

# Display results
if "ideas" in st.session_state:

    st.divider()
    st.subheader("🍽️ Your Five Breakfast Ideas")

    emojis = ["🥞", "🥗", "🥣", "🍞", "🥑"]

    for i, meal in enumerate(st.session_state["ideas"]):

        with st.container(border=True):

            st.markdown(
                f'<div class="meal-name">{emojis[i]} {i + 1}. {html.escape(str(meal["name"]))}</div>',
                unsafe_allow_html=True
            )

            st.write(meal["description"])

            st.markdown("### 🛒 Ingredients (one serving)")

            for ingredient in meal["ingredients"]:
                st.write(f"• {ingredient}")

            st.markdown("### 👩‍🍳 How to prepare")

            for step_number, step in enumerate(meal["preparation"], start=1):
                st.write(f"**Step {step_number}:** {step}")

            st.caption(f"🍽️ Serving: {meal['serving']}")
            st.caption(f"⏱️ Preparation time: {meal['prep_time']} minutes")

            st.markdown(
                f'<div class="nutrition">💪 Protein: {meal["protein_g"]} g'
                f' &nbsp;&nbsp; | &nbsp;&nbsp; 🔥 Calories: {meal["calories_kcal"]} kcal</div>',
                unsafe_allow_html=True
            )

    # Nutrition summary
    total_protein = sum(float(m["protein_g"]) for m in st.session_state["ideas"])
    total_calories = sum(float(m["calories_kcal"]) for m in st.session_state["ideas"])

    st.divider()
    st.subheader("📊 Nutrition Summary")

    c1, c2 = st.columns(2)
    c1.metric("Protein (all five servings)", f"{total_protein:g} g")
    c2.metric("Calories (all five servings)", f"{total_calories:g} kcal")

    # Download report
    report = "PROTEINPLATE AI - BREAKFAST REPORT\n\n"

    for i, meal in enumerate(st.session_state["ideas"], start=1):
        report += f"{i}. {meal['name']}\n"
        report += f"Description: {meal['description']}\n"
        report += f"Ingredients:\n"

        for ingredient in meal["ingredients"]:
            report += f"- {ingredient}\n"

        report += "Preparation:\n"

        for step_number, step in enumerate(meal["preparation"], start=1):
            report += f"{step_number}. {step}\n"

        report += f"Serving: {meal['serving']}\n"
        report += f"Protein: {meal['protein_g']} g\n"
        report += f"Calories: {meal['calories_kcal']} kcal\n"
        report += f"Preparation time: {meal['prep_time']} minutes\n\n"

    st.download_button(
        "📥 Download My Breakfast Report",
        data=report,
        file_name="proteinplate_breakfast_report.txt",
        mime="text/plain",
        use_container_width=True
    )

    st.caption(
        "Nutrition values are AI-generated estimates. Actual values depend "
        "on ingredient brands, quantities and cooking methods."
    )

st.divider()

st.markdown(
    "<center>🌿 Built with Python | Streamlit | LangChain | Anthropic AI</center>",
    unsafe_allow_html=True
)
