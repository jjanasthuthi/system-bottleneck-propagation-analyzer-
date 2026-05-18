import streamlit as st
import pandas as pd

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(page_title="System Propagation Analyzer", layout="wide")

# Custom CSS for professional styling
st.markdown("""
    <style>
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { background-color: #262730; border-radius: 4px; padding: 10px 20px; }
    .stTabs [aria-selected="true"] { border-bottom: 2px solid #ff4b4b !important; }
    div[data-testid="stMetricValue"] { color: #ff4b4b; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. DATA MAPPING (Scenarios & Suggesions) ---
sc_data = {
    "Online shopping": {
        "steps": ["Order placed", "Packing", "Dispatch", "Delivery"],
        "suggestions": ["📦 Add packing stations", "🚚 Route optimization"]
    },
    "Factory assembly": {
        "steps": ["Parts intake", "Assembly", "Quality Testing", "Packaging"],
        "suggestions": ["🤖 Automate Workstation", "👥 Add Shift Workers"]
    },
    "Data pipeline": {
        "steps": ["Data Ingestion", "Cleaning", "Transformation", "Loading"],
        "suggestions": ["🚀 Parallel Processing", "🧹 Auto-cleaning scripts"]
    },
    "Hospital ER": {
        "steps": ["Registration", "Consultation", "Tests (if needed)", "Medicine"],
        "suggestions": ["👨‍⚕️ Increase Doctors", "📋 Triage Desk"]
    },
    "Custom Scenario": {
        "steps": ["Step A", "Step B"],
        "suggestions": ["⚙️ Process Redesign", "📊 Resource Reallocation"]
    }
}

# --- 3. INITIALIZE SESSION STATE ---
if 'scenario' not in st.session_state:
    st.session_state.scenario = "Online shopping"
if 'steps' not in st.session_state:
    st.session_state.steps = [{"name": s, "time": 10.0} for s in sc_data["Online shopping"]["steps"]]

# --- 4. SCENARIO SELECTION UI ---
st.write("### 1. SELECT SYSTEM CONTEXT")
cols = st.columns(len(sc_data))
for i, sc_name in enumerate(sc_data.keys()):
    if cols[i].button(sc_name, use_container_width=True, type="primary" if st.session_state.scenario == sc_name else "secondary"):
        st.session_state.scenario = sc_name
        st.session_state.steps = [{"name": s, "time": 10.0} for s in sc_data[sc_name]["steps"]]
        st.rerun()

# --- 5. CUSTOM SCENARIO INPUT ---
if st.session_state.scenario == "Custom Scenario":
    new_sc_name = st.text_input("Enter your Custom Scenario Name:", value="My System")
    st.session_state.custom_label = new_sc_name
else:
    st.session_state.custom_label = st.session_state.scenario

st.divider()

# --- 6. DEFINE STEPS UI ---
current_sc = st.session_state.scenario
display_label = st.session_state.custom_label
st.write(f"### 2. DEFINE {display_label.upper()} STEPS")

updated_steps = []
for idx, step_data in enumerate(st.session_state.steps):
    r1, r2, r3, r4 = st.columns([0.5, 4, 4, 0.5])
    r1.write(f"**{idx+1}**")
    name = r2.text_input(f"Name {idx}", value=step_data["name"], key=f"n_{current_sc}_{idx}", label_visibility="collapsed")
    time = r3.number_input(f"Time {idx}", value=float(step_data["time"]), key=f"t_{current_sc}_{idx}", label_visibility="collapsed")
    if r4.button("🗑️", key=f"del_{current_sc}_{idx}"):
        st.session_state.steps.pop(idx)
        st.rerun()
    updated_steps.append({"name": name, "time": time})

st.session_state.steps = updated_steps

# --- 7. ADD NEW STEP COLUMN ---
st.write("---")
st.write("**Add a New Step to this Scenario:**")
a1, a2, a3 = st.columns([4, 4, 1])
new_n = a1.text_input("New Name", placeholder="e.g., Post-Treatment", key=f"add_n_{current_sc}", label_visibility="collapsed")
new_t = a2.number_input("New Time (min)", value=0.0, key=f"add_t_{current_sc}", label_visibility="collapsed")
if a3.button("+ Add", use_container_width=True):
    if new_n:
        st.session_state.steps.append({"name": new_n, "time": new_t})
        st.rerun()

# --- 8. CALCULATIONS & TABS ---
if st.session_state.steps:
    names = [s["name"] for s in st.session_state.steps]
    times = [s["time"] for s in st.session_state.steps]
    total_time, max_time = sum(times), max(times) if times else 1
    bottleneck = names[times.index(max_time)]

    st.divider()
    tab_analysis, tab_delay, tab_opt = st.tabs(["Analysis", "Delay simulation", "Optimization"])

    with tab_analysis:
        m1, m2 = st.columns(2)
        m1.metric("Bottleneck", bottleneck.upper())
        m2.metric("Total Time", f"{total_time} min")
        for n, t in zip(names, times):
            st.write(f"**{n}** ({t} min)")
            st.progress(t / max_time)

    with tab_delay:
        delay_step = st.selectbox("Expect delay in which step?", options=names, key=f"ds_{current_sc}")
        delay = st.slider("Unexpected Delay (min)", 0, 120, 10)
        curr, delay_idx = 0, names.index(delay_step)
        for i, (n, t) in enumerate(zip(names, times)):
            dur = t + (delay if n == delay_step else 0)
            status = "🔴 DELAY ORIGIN" if i == delay_idx else ("⚠️ AFFECTED" if i > delay_idx else "🟢 ON TIME")
            st.write(f"**{n}**: {curr} → {curr + dur} min | {status}")
            curr += dur

    with tab_opt:
        st.write("#### RECOMMENDED ACTIONS")
        st.info(f"Targeting Optimization for: **{bottleneck}**")
        suggestions = sc_data[current_sc]["suggestions"]
        opt_cols = st.columns(len(suggestions))
        for i, text in enumerate(suggestions):
            opt_cols[i].button(text, key=f"opt_{current_sc}_{i}", use_container_width=True)
else:
    st.warning("Please add steps.")