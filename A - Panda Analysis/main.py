import pandas as pd

df = pd.read_csv('IPL Dataset.csv')
print('Q1) Load the dataset into a pandas DataFrame and show')

print(f'Total number of matches:', len(df))
print(f'Column names:\n\n {df.columns.tolist()}')
print(f'First 5 rows of data: {df.head(5)}')
print(f'Describe the data:\n {df.describe()}')


print('\nQ2) Which player has won the most “Player of the Match” awards in games decided on the final ball?')

result = df[(df['win_by_runs'] == 1) | (df['win_by_wickets'] == 1)]
result = result['player_of_match'].value_counts()
print(result)

print('\nQ3) At Wankhede Stadium, is it more common to win by batting first (runs) or by batting second (wickets)?')

batting = df[(df['venue'] == 'Wankhede Stadium') & (df['toss_decision'] == 'bat')]
print('Batting first:', batting['winner'].value_counts().sum())

batting2nd = df[(df['venue'] == 'Wankhede Stadium') & (df['toss_decision'] == 'field')]
print('Batting 2nd:', batting2nd['winner'].value_counts().sum())
print('Answer: Batting Second')

print('\nQ4) Which team has the highest number of wins where the victory margin was greater than 50 runs?')

result = df[df['win_by_runs'] > 50]
print(result['winner'].value_counts().head(1))

print('\nQ5. How many times has the team that won the toss also set a target and won the match?')

result = df[(df['toss_winner'] == df['winner']) & (df['toss_decision'] == 'bat')]

print(result['toss_winner'].value_counts().head(1))

print('Q6. Which of the two umpires (umpire1 or umpire2) has officiated more matches involving the Kolkata Knight Riders')
