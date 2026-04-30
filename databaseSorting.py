import numpy as np
import pandas as pd
from datetime import datetime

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


def matchingMissing(db, idLoc):
    #Filling out dictionaries
    idCol = idLoc
    missGroups = {}
    for x, row in db.iterrows():
      missedCol = [ col for col in db.columns
      if row[col] == '' or pd.isna(row[col])]
      key = ", ".join(sorted(missedCol))
      missGroups.setdefault(key, []).append(row[idCol])
    missGroupsTable = []
    for group, idList in missGroups.items():
      missGroupsTable.append({"Missing Fields": group, "IDs": idList})
    return missGroupsTable


def dataValidation(db, idLoc, dataTypes):
  results = []
  for col in db.columns:
    expectType = dataTypes.get(col)
    for x, val in db[col].items():
      id = db.loc[x, idLoc]
      receivedType = typeSort(val)
      if expectType == 'Integer':
        if receivedType != 'int'  and val!='':
          results.append({
                        "id": id,
                        "column": col,
                        "received": receivedType,
                        "receivedData" : val
                    })
      if expectType == 'String (long)':
        if receivedType != 'longString' and not pd.isna(val):
          results.append({
                        "id": id,
                        "column": col,
                        "received": receivedType,
                        "receivedData" : val
                    })
      if expectType == 'String (short)':
        if receivedType != 'shortString' and not pd.isna(val):
          results.append({
                        "id": id,
                        "column": col,
                        "received": receivedType,
                        "receivedData" : val
                    })
      if expectType == 'Date':
        if receivedType != 'date' and not pd.isna(val):
          results.append({
                        "id": id,
                        "column": col,
                        "received": receivedType,
                        "receivedData" : val
                    })
  return pd.DataFrame(results)

def typeSort(val):
  if isinstance(val, int):
      return "int"
  if isinstance(val, float):
     return "int"
  if isinstance(val, str):
      return "longString" if len(val) >= 25 else "shortString"
  if isinstance(val, (pd.Timestamp, datetime)):
      return "date"
  return type(val).__name__