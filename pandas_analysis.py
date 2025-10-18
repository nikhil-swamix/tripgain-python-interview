

import pandas as pd


df = pd.read_csv("matches.csv")

Total_number_of_matches = len(df)
print(f" Total_number_of matches:{Total_number_of_matches}")
print( f"the column names are: {df.columns}")

print(f"the first 5 rows are{df.head(5)}")
print(df.describe())


last_ball= df[(df["win_by_runs"] == 1) | (df["win_by_wickets"] == 1)]
result1=last_ball["player_of_match"].value_counts()
print(result1.head(10))
print("Total such matches:", last_ball.shape[0])
print("-" * 60)

big_wins = df[df["win_by_runs"] > 50]
result4 = big_wins["winner"].value_counts()
print(result4.head(10))
print("Total matches with >50 run margin:", big_wins.shape[0])
print("-" * 60)