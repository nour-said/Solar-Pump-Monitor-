import streamlit as st
from datetime import date

# DESIGN-TO-CODE: change this label to match your Figma button.
DETAIL_BUTTON = "Open details"

# Sample data, not live measurements. No equipment control or permanent records.
PROJECT = 'Solar Pump Energy Monitor'
LABELS = ['Energy used (kWh)', 'Energy intensity (kWh/m³)']
FIELDS = ['Energy used (kWh)', 'Water delivered (m³)']
RECORDS = {'Pump A': {'values': [20.0, 22.0, 18.0, 25.0, 23.0, 21.0, 24.0], 'second': 0.6}, 'Pump B': {'values': [14, 16, 15, 17, 16, 17, 18], 'second': 0.45}, 'Pump C (missing)': {'values': [], 'second': None}}
DEFAULTS = {'Pump A': [24, 40], 'Pump B': [18, 40]}
ACTION = 'Review energy and flow readings'
INVALID = 'Zero delivered volume: intensity unavailable'
REVIEW = 'Check energy intensity (demo limit 0.5 kWh/m³).'

# PYTHON LOGIC: validate input, then calculate the two displayed indicators.
def calculate(a, b, current, second):
    if a < 0 or b <= 0:
        return None
    return a, a / b

def needs_review(a,b,current,second):
    return b>0 and a/b>0.5

def fmt(x):
    return "Unavailable" if x is None else f"{x:g}"

def go(page):
    st.session_state.page = page

def change_record():
    st.session_state.page = "Overview"
    st.session_state.result = None

def metric_cards(values):
    left,right = st.columns(2)
    left.metric(LABELS[0],fmt(values[0]))
    right.metric(LABELS[1],fmt(values[1]))

# FIGMA screen 1: dashboard, selector, KPI cards, trend and navigation.
st.title(PROJECT)
st.caption("Classroom sample data • not live • Day 7")
if "page" not in st.session_state:
    st.session_state.page = "Overview"
    st.session_state.result = None
selected = st.selectbox('Select Pump',list(RECORDS), key="record",on_change=change_record)
r = RECORDS[selected]
values = r["values"]
current = values[-1] if values else None
second = r["second"]
missing = current is None or second is None
page = st.session_state.page

if page == "Overview":
    st.subheader("Overview / Dashboard")
    metric_cards((current,second))
    if missing:
        st.warning("Data unavailable. Request a verified record.")
    else:
        st.info(ACTION)
        st.write('Energy use (kWh)')
        st.bar_chart({'Energy use (kWh)': values})
    st.button(DETAIL_BUTTON,on_click=go,args=("Details",))
    st.button("Check unavailable-data state",on_click=go,args=("Unavailable",))

# FIGMA screen 2: inputs are now working widgets.
elif page == "Details":
    st.subheader("Details / Data entry")
    st.write("Record:",selected)
    if missing:
        st.warning("No verified record to edit.")
        st.button("Review record",on_click=go,args=("Unavailable",))
    else:
        a0,b0 = DEFAULTS[selected]
        a = st.number_input(FIELDS[0],value=float(a0),key="input_a_"+selected)
        b = st.number_input(FIELDS[1],value=float(b0),key="input_b_"+selected)
        if st.button("Review record"):
            result = calculate(a,b,current,second)
            st.session_state.result = result
            st.session_state.inputs = (a,b)
            go("Review" if result is not None else "Unavailable")
            st.rerun()
    st.button("Back to dashboard",on_click=go,args=("Overview",))

# FIGMA screen 3: Python results, not fixed text.
elif page == "Review":
    st.subheader("Review / Next step")
    result = st.session_state.result
    if missing or result is None:
        st.warning("No confirmed result. Return to details.")
    else:
        a,b = st.session_state.inputs
        st.write(FIELDS[0],a)
        st.write(FIELDS[1],b)
        st.caption("Calculated preview / not a saved record")
        metric_cards(result)
        if needs_review(a,b,current,second):
            st.warning(REVIEW)
        else:
            st.info(ACTION)
    st.button("Back to dashboard",on_click=go,args=("Overview",))
    st.button("Check another record",on_click=go,args=("Details",))

# FIGMA screen 4: missing or invalid data, never a false zero.
else:
    st.subheader("Unavailable / Validation")
    st.warning("Cannot verify record. " + ("Selected record is missing." if missing else INVALID))
    st.write("No confirmed result is shown. Check the input or source.")
    st.button("Return to details",on_click=go,args=("Details",))
    st.button("Back to dashboard",on_click=go,args=("Overview",))
