import pandas as pd

df = pd.read_csv("matches.csv")

print("Q1:")
print("Total matches:", len(df))
print("Column names:", df.columns.tolist())
print("First 5 rows:")
print(df.head())
print("Description:")
print(df.describe())

close_matches = df[(df['win_by_runs'] == 1) | (df['win_by_wickets'] == 1)]
print("\nQ2:")
print(close_matches['player_of_match'].value_counts().idxmax())

wankhede = df[df['venue'] == "Wankhede Stadium"]
bat_first_wins = (wankhede['win_by_runs'] > 0).sum()
bat_second_wins = (wankhede['win_by_wickets'] > 0).sum()
print("\nQ3:")
print("Bat First Wins:", bat_first_wins)
print("Bat Second Wins:", bat_second_wins)

big_win_runs = df[df['win_by_runs'] > 50]
print("\nQ4:")
print(big_win_runs['winner'].value_counts().idxmax())

count = ((df['toss_winner'] == df['winner']) & (df['toss_decision'] == 'bat')).sum()
print("\nQ5:")
print(count)

kkr_matches = df[(df['team1'] == "Kolkata Knight Riders") | (df['team2'] == "Kolkata Knight Riders")]
umpire1_count = kkr_matches['umpire1'].value_counts()
umpire2_count = kkr_matches['umpire2'].value_counts()
umpire_total = umpire1_count.add(umpire2_count, fill_value=0).sort_values(ascending=False)
print("\nQ6:")
print(umpire_total.head())
