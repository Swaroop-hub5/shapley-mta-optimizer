import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os
from src.gen_data import generate_synthetic_data
from src.mta_model import AttributionModel
from src.utils import format_currency

# Page Config
st.set_page_config(page_title="MTA Optimizer", layout="wide")
st.title("📊 Multi-Touch Attribution: Spend Optimizer")

# --- 1. Data Loader ---
@st.cache_data
def load_data():
    path = 'data/journeys.csv'
    if not os.path.exists(path):
        return generate_synthetic_data()
    return pd.read_csv(path)

if st.button("🔄 Regenerate Synthetic Data"):
    st.cache_data.clear()
    generate_synthetic_data()
    st.rerun()

df = load_data()
st.sidebar.header("Dataset Info")
st.sidebar.markdown(f"**Journeys:** {len(df):,}")
st.sidebar.markdown(f"**Total Conversions:** {df['conversion'].sum():,}")
st.sidebar.markdown(f"**Conv Rate:** {df['conversion'].mean():.2%}")

# --- 2. Model Execution ---
model = AttributionModel(df)
lt_res = model.run_last_touch()
shap_res = model.run_shapley_value()

# --- 3. Visualization ---
st.subheader("Last-Touch vs. Shapley Value Comparison")

# Prepare Data for Plot
channels = list(lt_res.keys())
lt_vals = [lt_res[c] for c in channels]
shap_vals = [shap_res[c] for c in channels]

fig = go.Figure(data=[
    go.Bar(name='Last-Touch (Baseline)', x=channels, y=lt_vals, marker_color='#A0AEC0'),
    go.Bar(name='Shapley Value (Optimized)', x=channels, y=shap_vals, marker_color='#48BB78')
])
fig.update_layout(barmode='group', title="Attribution Credit Distribution", height=400)
st.plotly_chart(fig, use_container_width=True)

# --- 4. ROAS Optimizer & Credit Shift ---

st.subheader("💰 ROAS Optimization Recommendations")

col1, col2 = st.columns([2, 1])

with col1:
    # Calculate Shift
    opt_data = []
    for c in channels:
        shift = shap_res[c] - lt_res[c]
        status = "Under-valued (Scale)" if shift > 0 else "Over-valued (Cut)"
        opt_data.append({
            "Channel": c,
            "Last-Touch %": lt_res[c],
            "Shapley %": shap_res[c],
            "Shift": shift,
            "Recommendation": status
        })
    
    opt_df = pd.DataFrame(opt_data)
    
    # Styling the dataframe
    def color_shift(val):
        color = '#C6F6D5' if val > 0 else '#FED7D7'
        return f'background-color: {color}; color: black'

    st.dataframe(
        opt_df.style.format({
            "Last-Touch %": "{:.1%}",
            "Shapley %": "{:.1%}",
            "Shift": "{:+.1%}"
        }).applymap(lambda x: 'color: green' if x == "Under-valued (Scale)" else 'color: red', subset=['Recommendation']),
        use_container_width=True
    )

with col2:
    st.info("""
    **Senior Engineer Insight:**
    
    * **Over-Valued:** Channels like *In-Game Task* often claim credit for users who were already converted by earlier steps.
    * **Under-Valued:** *Rewarded Video* often starts the journey but gets 0 credit in Last-Touch. 
    
    **Action:** Shift budget from 'Over-valued' to 'Under-valued' channels to lower overall CPA.
    """)