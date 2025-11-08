
import pandas as pd
import numpy as np

# q1
df = pd.read_csv('./matches.csv')

print(f"Total number of matches: {len(df)}\n")
print(f"Columns in the dataset: {df.columns.tolist()}\n")
print(f"First 5 rows of the dataset:\n{df.head()}\n")
print(f"Summary statistics of the dataset:\n{df.describe()}\n")

# q2
l = list(df[df['win_by_wickets'] == 1]['player_of_match'].values)

for i in list(df[df['win_by_runs'] == 1]['player_of_match'].values):
    l.append(i)

res = [0]*len(l)

for i in df['player_of_match']:
    if i in l:
        res[l.index(i)] += 1

player_counts = pd.Series(l).value_counts()
top_player = player_counts.idxmax()
r = l.index(top_player)

print(f"Player with most MOTM awards on matches won on the last ball : {l[r]}")

# q3
wankhede = df[df['venue'].fillna('').str.contains('Wankhede Stadium', case=False)]
wins_by_runs = (wankhede['win_by_runs'] > 0).sum()
wins_by_wickets = (wankhede['win_by_wickets'] > 0).sum()

if wins_by_runs > wins_by_wickets:
    more_common = 'batting first (runs)'
elif wins_by_wickets > wins_by_runs:
    more_common = 'batting second (wickets)'
else:
    more_common = 'equally common'

print(f"At Wankhede Stadium, more common: {more_common} (runs: {wins_by_runs}, wickets: {wins_by_wickets})\n")

# q4
big_run_wins = df[df['win_by_runs'] > 50]

if big_run_wins.empty:
    print("No wins with victory margin > 50 runs")
else:
    counts = big_run_wins['winner'].value_counts()
    top_team = counts.idxmax()
    print(f"Team with highest number of wins by >50 runs: {top_team} ({counts[top_team]})")

# q5
mask_set_target_and_won = (df['toss_decision'].fillna('').str.lower() == 'bat') & (df['winner'] == df['toss_winner'])
print(f"Times toss winner set target and won: {int(mask_set_target_and_won.sum())}\n")

# q6
kkr_df = df[(df['team1'] == 'Kolkata Knight Riders') | (df['team2'] == 'Kolkata Knight Riders')]

u1 = kkr_df['umpire1'].notna().sum()
u2 = kkr_df['umpire2'].notna().sum()

if u1 > u2:
    ump_more = 'umpire1'
elif u2 > u1:
    ump_more = 'umpire2'
else:
    ump_more = 'tie'

print(f"More KKR matches officiated: {ump_more} (umpire1: {u1}, umpire2: {u2})\n")
