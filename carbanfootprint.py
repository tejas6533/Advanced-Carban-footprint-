import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from sklearn.linear_model import LinearRegression
# import openai  # Uncomment and set API key if you want AI suggestions

# -------------------------
# Emission factors (kgCO2/unit)
# -------------------------
EMISSION_FACTORS = {
    "India": {
        "Car": 0.14,
        "Bus": 0.07,
        "Train": 0.04,
        "Bike": 0.0,
        "Flight_Short": 0.15,
        "Flight_Long": 0.11,
        "Electricity": 0.82,
        "LPG": 2.9,
        "Shopping": 0.05,
        "Diet": {"Vegetarian": 1.0, "Non-Vegetarian": 2.5, "Vegan": 0.8},
        "Waste": 0.1,
        "Water": 0.0003
    },
    "USA": {
        "Car": 0.25,
        "Bus": 0.12,
        "Train": 0.06,
        "Bike": 0.0,
        "Flight_Short": 0.20,
        "Flight_Long": 0.15,
        "Electricity": 0.45,
        "LPG": 2.7,
        "Shopping": 0.07,
        "Diet": {"Vegetarian": 1.2, "Non-Vegetarian": 3.0, "Vegan": 0.9},
        "Waste": 0.2,
        "Water": 0.0003
    }
}

# -------------------------
# Climate Change Equivalents
# -------------------------
TREE_CO2_ABSORPTION = 0.021
CAR_CO2 = 4.6
HOUSE_CO2 = 4.0
FLIGHT_CO2 = 1.0

# -------------------------
# Streamlit Setup
# -------------------------
st.set_page_config(layout="wide", page_title="🌱 Carbon & Climate Calculator")
st.title("🌍 Advanced Personal Carbon Footprint Calculator")

# -------------------------
# User Inputs
# -------------------------
st.subheader("🌏 Select Your Country")
country = st.selectbox("Country", list(EMISSION_FACTORS.keys()))

col1, col2 = st.columns(2)

with col1:
    st.subheader("🚗 Daily commute")
    distance = st.slider("Commute distance (km/day)", 0.0, 100.0, 10.0)
    transport_mode = st.selectbox("Transport mode", ["Car", "Bus", "Train", "Bike"])

    st.subheader("✈️ Flights per year")
    short_flight = st.number_input("Short flights (<3 hrs)", 0, 20, 0)
    long_flight = st.number_input("Long flights (>3 hrs)", 0, 20, 0)

    st.subheader("💡 Electricity")
    electricity = st.slider("Monthly electricity (kWh)", 0.0, 2000.0, 200.0)

    st.subheader("🍳 Cooking fuel (LPG)")
    lpg = st.number_input("LPG used (kg/month)", 0.0, 100.0, 5.0)

with col2:
    st.subheader("🛒 Shopping & Lifestyle")
    shopping = st.number_input("Monthly shopping (₹/USD spent)", 0.0, 50000.0, 2000.0)

    st.subheader("🍽️ Food & Diet")
    meals = st.number_input("Meals per day", 0, 10, 3)
    diet_type = st.selectbox("Diet type", ["Vegetarian", "Non-Vegetarian", "Vegan"])

    st.subheader("🗑️ Waste & Water")
    waste = st.slider("Weekly waste (kg)", 0.0, 200.0, 10.0)
    water = st.number_input("Daily water use (litres)", 0.0, 1000.0, 150.0)

# -------------------------
# Normalize Inputs (Yearly)
# -------------------------
distance_yearly = distance * 365
electricity_yearly = electricity * 12
lpg_yearly = lpg * 12
shopping_yearly = shopping * 12
meals_yearly = meals * 365
waste_yearly = waste * 52
water_yearly = water * 365
short_flight_km = short_flight * 1000
long_flight_km = long_flight * 4000

# -------------------------
# Emission Calculations
# -------------------------
factors = EMISSION_FACTORS[country]

transport_emission = factors[transport_mode] * distance_yearly / 1000
electricity_emission = factors["Electricity"] * electricity_yearly / 1000
lpg_emission = factors["LPG"] * lpg_yearly / 1000
diet_emission = factors["Diet"][diet_type] * meals_yearly / 1000
waste_emission = factors["Waste"] * waste_yearly / 1000
water_emission = factors["Water"] * water_yearly / 1000
shopping_emission = factors["Shopping"] * shopping_yearly / 1000
flight_emission = (factors["Flight_Short"]*short_flight_km + factors["Flight_Long"]*long_flight_km)/1000

total_emission = round(transport_emission + electricity_emission + lpg_emission +
                       diet_emission + waste_emission + water_emission +
                       shopping_emission + flight_emission, 2)

# -------------------------
# Results
# -------------------------
if st.button("Calculate CO2 Emissions"):
    st.header("📊 Results")
    
    data = pd.DataFrame({
        "Category": ["Transportation", "Flights", "Electricity", "Cooking Fuel", "Diet", "Shopping", "Waste", "Water"],
        "Emissions (tonnes CO2/year)": [transport_emission, flight_emission, electricity_emission,
                                        lpg_emission, diet_emission, shopping_emission, waste_emission, water_emission]
    })
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.subheader("Category Breakdown")
        st.dataframe(data.style.highlight_max(axis=0, color="lightgreen"))
        
        fig_pie = px.pie(data, names="Category", values="Emissions (tonnes CO2/year)",
                         title="Emissions Share by Category")
        st.plotly_chart(fig_pie, use_container_width=True)
        
        fig_bar = px.bar(data, x="Category", y="Emissions (tonnes CO2/year)", text_auto=True,
                         title="Emissions by Category")
        st.plotly_chart(fig_bar, use_container_width=True)
        
    with col4:
        st.subheader("🌍 Total Carbon Footprint")
        st.success(f"Your total footprint is **{total_emission} tonnes CO2/year**")
        
        st.markdown("""
### 🔮 AI Insights (Personalized Tips)
- 🚗 Reduce car travel or switch to public transport.
- 🍽️ Eat more plant-based meals.
- 💡 Save electricity by turning off unused appliances.
- ✈️ Reduce flights if possible.
""")
        
        st.markdown("""
### 🌱 Tips to Reduce
- Use public transport or EVs more often
- Switch to renewable energy sources
- Eat more plant-based meals
- Reduce flights and shop mindfully
- Recycle waste and conserve water
""")
        
        st.markdown("""
### 🌎 Global Averages (2021)
- India: ~1.9 tonnes CO₂ per person
- USA: ~15.2 tonnes CO₂ per person
""")
        
    # Export CSV
    csv = data.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download Results as CSV", data=csv, file_name="carbon_footprint.csv", mime="text/csv")
    
    # -------------------------
    # Climate Change Impact
    # -------------------------
    st.header("🌡️ Climate Change Footprint")
    
    trees_needed = int(total_emission / TREE_CO2_ABSORPTION)
    cars_equiv = round(total_emission / CAR_CO2, 1)
    homes_equiv = round(total_emission / HOUSE_CO2, 1)
    flights_equiv = round(total_emission / FLIGHT_CO2, 1)
    
    col5, col6 = st.columns(2)
    with col5:
        st.subheader("🌳 Trees Required")
        st.info(f"You would need **{trees_needed:,} trees** to absorb your yearly emissions.")
        
        st.subheader("🚗 Car Equivalent")
        st.info(f"Your footprint equals emissions from **{cars_equiv} cars** in a year.")
    
    with col6:
        st.subheader("🏠 Household Energy")
        st.info(f"Equivalent to powering **{homes_equiv} homes** for a year.")
        
        st.subheader("✈️ Flight Equivalent")
        st.info(f"Same as **{flights_equiv} short flights** per passenger.")
    
    # -------------------------
    # ML Prediction of Future Footprint
    # -------------------------
    st.header("📈 Predicted Future Footprint (ML)")
    
    # Simple ML model: predict based on distance, electricity, diet score
    diet_score = 1 if diet_type=="Vegetarian" else (2 if diet_type=="Vegan" else 3)
    X_train = np.array([[10,200,1],[20,400,2],[5,100,1.5]])
    y_train = np.array([5,8,3])
    model = LinearRegression()
    model.fit(X_train, y_train)
    
    future_input = np.array([[distance*0.8, electricity*0.9, diet_score]])
    predicted = model.predict(future_input)
    st.success(f"📊 Predicted footprint with small reductions: {predicted[0]:.2f} tonnes/year")
