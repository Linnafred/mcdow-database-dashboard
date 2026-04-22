import numpy as np
import pandas as pd
import datetime

def categoryAnalysis(db, selected):
    #Databse import
    numRows=len(db)

    
    categories = selected
    groupSummary = []
    
    for category, cols in categories.items():
        cols = [c for c in cols if c in db.columns]
        if not cols:
            continue
        filled = db[cols].notna().sum()
        percent = (filled / numRows) * 100

        for col in cols:
            groupSummary.append({
                "group": category,
                "Column": col,
                "NumberComplete": filled[col],
                "PercentComplete": percent[col]
            })
    
    

    df = pd.DataFrame(groupSummary)
    return df


def matchingMissingSort(db, idLoc, multiCount):
    #Filling out dictionaries
    idCol = db.columns[idLoc]
    thisColHas = {col: db.loc[db[col].notna() & (db[col] != ''), idCol].tolist() for col in db.columns}
    missingData = {col: db.loc[db[col].isna() | (db[col] == ''), idCol].tolist() for col in db.columns}

    


    if(False):
        #Priting results
        print("Number of items that have each datatype")
        print(db.notna().sum())

        print("Number of items LACK have each datatype")
        print(db.isna().sum())


#def dataValidation(db, idLoc, ??):


#def ignore