import pandas as pd
import streamlit as st
import databaseSorting as ds

# Show the page title and description.
st.set_page_config(page_title="Database output")
st.title("Health Check and Sorting")
st.write(
    """
    This app helps analyze your database, and provides a 
    health update on various parts. Please upload your file and select
    """
)

# Load the data from a CSV. We're caching this so it doesn't reload every time the app
# reruns (e.g. if the user interacts with the widgets).
@st.cache_data
def load_data(csvName):
    df = pd.read_csv(csvName)
    return df

uploadFile = st.file_uploader("Upload CSV", type=["csv"])
if uploadFile is not None:
    df = load_data(uploadFile)
else:
    df=load_data("data/RandomData.csv")

if "selected" not in st.session_state:
        st.session_state.selected = {
            "Required": set(),
            "Measurement": set(),
            "Historical": set()
            } 

idLoc = st.selectbox(
    "Reference Name",
    options = list(df.columns),
    )
optional = st.multiselect(
    "Columns to exclude (Leave blank to include everything)",
    options=list(df.columns),
    default=set(),
)
matExclude = []
if "Material" in list(df.columns):
    matExclude = st.multiselect(
        "Materials to exclude (Leave blank to include everything)",
        options=df["Material"].unique(),
        default=set(),
    )


df = df.drop(optional,axis=1)
# dfUse = df.drop(matExclude)
# dfUse = df[df["Material"]!=matExclude]

colCat = st.toggle("Column Categorization")
if(colCat):
    # Show a multiselect widget with the genres using `st.multiselect`.
    required = st.multiselect(
        "Required",
        options=list(df.columns),
        default=list(st.session_state.selected.get("Required", [])),
    )
    measurement = st.multiselect(
        "Measurement",
        options=list(df.columns),
        default=list(st.session_state.selected.get("Measurement", [])),
    )
    historical = st.multiselect(
        "Historical",
        options=list(df.columns),
        default=list(st.session_state.selected.get("Historical", [])),
    )

    st.session_state.selected = {
    "Required": required,
    "Measurement Data": measurement,
    "Historical Data": historical,
    }

dataVal = st.toggle("Data Validation")
if(dataVal):
    for col in list(df.columns):
        st.selectbox(col, ["String (short)", "String (long)", "Integer", "Date"], index=0)

missMatch = st.toggle("Missing Matching")

st.title("Analyze Data")
if st.button("Run", use_container_width=True):
    if(colCat):
        results = ds.categoryAnalysis(df, st.session_state.selected)
        for group in results["group"].unique():
            groupedData = results[results["group"] == group]
            groupedData = groupedData.drop(columns=["group"])
            worst = groupedData.loc[groupedData["PercentComplete"].idxmin()]
            lowPct = f"{worst['PercentComplete']:.1f}%"
            with st.expander(f"{group} ({lowPct})"):
                st.dataframe(groupedData, use_container_width=True, hide_index=True)
    #if(dataVal):

    #if(missMatch):