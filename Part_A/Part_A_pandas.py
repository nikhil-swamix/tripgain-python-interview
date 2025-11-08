import pandas as pd
df=pd.read_csv("matches.csv")

#Question 1
#total number of matches
x=df["id"].count()
print(x)
print("-----------------------------------")

#column names
for col in df.columns:
    print(col)
print("-----------------------------------")

#First 5 rows of Data
print(df.head())
print("-----------------------------------")

#Describe the data
print(df.info())
print(df.describe())


#Question 2
x=df[((df['win_by_runs'] == 1) | (df['win_by_wickets'] == 1))]
print(x)
print(x['player_of_match'].value_counts())

#Question3
x=df[(df["venue"]=="Wankhede Stadium")]
wbr=x[(x["win_by_runs"]!=0)]
wbw=x[(x["win_by_wickets"]!=0)]

if wbr["id"].count() > wbw["id"].count():
    print("win by batting first is more")
else:
    print("win by batting second is more")

#Question 4
x=df[(df["win_by_runs"]>50)]
print(x["winner"].value_counts().index[0])

