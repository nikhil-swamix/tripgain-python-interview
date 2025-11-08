import pandas as pd 
import numpy as np

data = pd.read_csv("/Users/vishnuadithya/Documents/tripgain/data/matches.csv")


# Q1.

print("Total number of matches:", len(data))
print("Column names:", data.columns.tolist())
print("First 5 rows:\n", data.head())
print("Describe the data:\n", data.describe(include='all'))


 # Q2. 

print("final ball POM")
final_ball = data[((data['win_by_runs'] == 1) | (data['win_by_wickets'] == 1))]
pom = final_ball['player_of_match'].value_counts()
print(pom.idxmax())

# Q3.

# wankhede = data[data['venue'].str.contains('Wankhede', case=False, na=False)]
wankhede = data[data['venue']=='Wankhede Stadium']
bat_first_wins = wankhede[wankhede['win_by_runs'] > 0].shape[0]
bat_second_wins = wankhede[wankhede['win_by_wickets'] > 0].shape[0]

if bat_first_wins > bat_second_wins:
    print("More common to win by batting first .")
elif bat_second_wins > bat_first_wins:
    print("More common to win by batting second.")
else:
    print("Both are equally common.")


# Q4.
big_wins = data[data["win_by_runs"] > 50]
team_results = big_wins["winner"].value_counts()

team_with_most_big_wins = team_results.idxmax()
num_big_wins = int(team_results.max())
print("Team with the most wins by more than 50 runs:",team_with_most_big_wins ," ",num_big_wins),


# Q5.
toss_bat_win = data[(data["toss_winner"] == data["winner"]) & (data["toss_decision"].str.lower() == "bat")]
print("Times toss winner set a target and won:", len(toss_bat_win))


#Q6. 

# Q6.
kkr_matches = data[(data["team1"] == "Kolkata Knight Riders") | (data["team2"] == "Kolkata Knight Riders")]
umpire1_count = kkr_matches["umpire1"].value_counts()
umpire2_count = kkr_matches["umpire2"].value_counts()

most_umpire1 = umpire1_count.idxmax()
most_umpire2 = umpire2_count.idxmax()

total_umpire1 = umpire1_count.max()
total_umpire2 = umpire2_count.max()

if total_umpire1 > total_umpire2:
    print(most_umpire1 ,"umpire1 has officiated more KKR matches: ",total_umpire1)
elif total_umpire2 > total_umpire1:
    print(most_umpire2, "umpire2 has officiated more KKR matches: ",total_umpire2)
else:
    print("Both have officiated the same number of KKR matches:", total_umpire1)