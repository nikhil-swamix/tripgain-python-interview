import numpy as np
import pandas as pd

df = pd.read_csv('matches.csv')
print("Total number of matches:", df.shape[0])
print("Column names:", df.columns.tolist())
print("First 5 rows of data:")
print(df.head())
print("Describe the data:")
print(df.describe())


final_ball_matches = df[((df['win_by_runs'] == 1) | (df['win_by_wickets'] == 1))]
player_of_match_counts = final_ball_matches['player_of_match'].value_counts()
top_player = player_of_match_counts.idxmax()
top_wins = player_of_match_counts.max()
print(f"Player with most 'Player of the Match' awards in final ball games: {top_player} with {top_wins} awards")



wankhede_matches = df[df['venue'] == 'Wankhede Stadium']
wins_by_runs = wankhede_matches[wankhede_matches['win_by_runs'] > 0].shape[0]
wins_by_wickets = wankhede_matches[wankhede_matches['win_by_wickets'] > 0].shape[0]
if wins_by_runs > wins_by_wickets:
    print("At Wankhede Stadium, it is more common to win by batting first (runs).")
elif wins_by_wickets > wins_by_runs:
    print("At Wankhede Stadium, it is more common to win by batting second (wickets).")
else:
    print("At Wankhede Stadium, wins by runs and wickets are equally common.")
print(f"Wins by runs: {wins_by_runs}, Wins by wickets: {wins_by_wickets}")



big_win_matches = df[df['win_by_runs'] > 50]
team_win_counts = big_win_matches['winner'].value_counts()
top_team = team_win_counts.idxmax()
top_team_wins = team_win_counts.max()
print(f"Team with highest number of wins with margin greater than 50 runs: {top_team} with {top_team_wins} wins")


toss_and_match_wins = df[(df['toss_winner'] == df['winner']) & (df['win_by_runs'] > 0)].shape[0]
print(f"Number of times the team that won the toss also set a target and won the match: {toss_and_match_wins}")



kkr_matches = df[(df['team1'] == 'Kolkata Knight Riders') | (df['team2'] == 'Kolkata Knight Riders')]
umpire1_counts = kkr_matches['umpire1'].value_counts()
umpire2_counts = kkr_matches['umpire2'].value_counts()  
total_umpire_counts = umpire1_counts.add(umpire2_counts, fill_value=0)
top_umpire = total_umpire_counts.idxmax()
top_umpire_matches = int(total_umpire_counts.max())
print(f"Umpire who officiated more matches involving Kolkata Knight Riders: {top_umpire} with {top_umpire_matches} matches")

