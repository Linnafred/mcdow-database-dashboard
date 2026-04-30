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

# Load the data from a CSV
@st.cache_data
def load_data(csvName):
    df = pd.read_csv(csvName, parse_dates=True)
    return df

#Load specific CSV
uploadFile = st.file_uploader("Upload CSV", type=["csv"])
if uploadFile is not None:
    df = load_data(uploadFile)
else:
    df=load_data("data/RandomData.csv")

#Save Info so will persist across toggle
if "selected" not in st.session_state:
        st.session_state.selected = {
            "Required": set(),
            "Measurement": set(),
            "Historical": set()
            } 

#Takes in and then removes items 
optional = st.multiselect(
    "Columns to exclude (Leave blank to include everything)",
    options=list(df.columns),
    default=set(),
)
dfFilter = df.drop(optional,axis=1)

#Store what should be considered basic ID info
idLoc = st.selectbox(
    "Reference Name",
    options = list(dfFilter.columns),
    )



#Excludes Items based on specific material. C
matExclude = []
if "Material" in list(dfFilter.columns):
    matExclude = st.multiselect(
        "Materials to exclude (Leave blank to include everything)",
        options=df["Material"].unique(),
        default=set(),
    )
    dfFilter = dfFilter[~dfFilter["Material"].isin(matExclude)]


colCat = st.toggle("Column Categorization")
if(colCat):
    # Show a multiselect widget with the genres using `st.multiselect`.
    required = st.multiselect(
        "Required",
        options=list(dfFilter.columns),
        default=list(st.session_state.selected.get("Required", [])),
    )
    measurement = st.multiselect(
        "Measurement",
        options=list(dfFilter.columns),
        default=list(st.session_state.selected.get("Measurement", [])),
    )
    historical = st.multiselect(
        "Historical",
        options=list(dfFilter.columns),
        default=list(st.session_state.selected.get("Historical", [])),
    )

    st.session_state.selected = {
    "Required": required,
    "Measurement Data": measurement,
    "Historical Data": historical,
    }

dataVal = st.toggle("Data Validation")
if(dataVal):
    dataTypes = {}
    for col in list(dfFilter.columns):
        dataTypes[col] = st.selectbox(col, ["String (short)", "String (long)", "Integer", "Date"], index=0)

missMatch = st.toggle("Missing Matching")

st.title("Analyze Data")
if st.button("Run", use_container_width=True):
    if(colCat):
        st.subheader("Column Categorization Completeness")
        results = ds.categoryAnalysis(dfFilter, st.session_state.selected)
        for group in results["group"].unique():
            groupedData = results[results["group"] == group]
            groupedData = groupedData.drop(columns=["group"])
            worst = groupedData.loc[groupedData["PercentComplete"].idxmin()]
            lowPct = f"{worst['PercentComplete']:.1f}%"
            with st.expander(f"{group} ({lowPct})"):
                st.dataframe(groupedData, use_container_width=True, hide_index=True)
    if(dataVal):
        st.subheader("Data Validation")
        dataValResults = ds.dataValidation(dfFilter, idLoc, dataTypes)
        for col in dataValResults["column"].unique():
            col_data = dataValResults[dataValResults["column"] == col]

            with st.expander(f"{col} ({dataTypes[col]})"):
                st.dataframe(col_data, use_container_width=True, hide_index=True)

    if(missMatch):
        st.subheader("Missing Matching")
        missMatchResults = ds.matchingMissing(dfFilter, idLoc)
        with st.expander("MissingData"):
            st.dataframe(missMatchResults, use_container_width=True, hide_index=True)

