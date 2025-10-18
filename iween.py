import pandas as pd
import numpy as np

ipl_df=pd.read_csv('ipl_df.csv')
# print(ipl_df)


del ipl_df['Unnamed: 0']
del ipl_df['umpire3']
def inf():
    return ipl_df.info()
inf()

#data cleaning

# ipl_df['city']=ipl_df['city'].fillna('unknown')
# ipl_df['winner']=ipl_df['winner'].fillna('unknown')
# ipl_df['player_of_match']=ipl_df['player_of_match'].fillna('unknown')
# ipl_df['umpire1']=ipl_df['umpire1'].fillna('unknown')
# ipl_df['umpire2']=ipl_df['umpire2'].fillna('unknown')
# del ipl_df['unnamed: 0']
# ipl_df['date'] = pd.to_datetime(ipl_df['date'], format="%Y-%m-%d")
# ipl_df.reset_index()
# ipl_df.to_csv('ipl_df')
# print(ipl_df['date'])




#total noof matches

def total_number_matches():
    a=ipl_df.shape
    return f'tota number of matches={a[0]}'
print(total_number_matches())


#coluns names
def columns_names():
    return ipl_df.columns.to_list()
print(columns_names())


#first 5 rows of a data

def first_five_rows():
    return ipl_df.head(5)
print(first_five_rows())



#describe the data

def describe_data():
    return ipl_df.describe(include='all')
print(describe_data())


#most player of the matchs wo by a player
def most_player_of_the_match():
    a=ipl_df['player_of_match'].value_counts().idxmax()
    return f'most player of the matche got by {a}'
print(most_player_of_the_match())


#3. At Wankhede Stadium, is it more common to win by batting first (runs) or by batting second(wickets)?
# df['winn'][df['win-byruns']>50].v.idmx

a=ipl_df['venue'].value_counts()
b=a[1:2]
# c=np.where(ipl_df['team1']==ipl_df['winner'],ipl_df['team2'],ipl_df['team1'])
#     return ipl_df['venue'].value_counts().idxmax()

def wankhede_stadium():
    c=ipl_df.groupby('venue')
    loc=list(c.groups.keys())
    group=c.get_group(loc[-1])
    print(group['toss_decision'].value_counts().idxmax())
wankhede_stadium()

#Which team has the highest number of wins where the victory margin was greater than 50 runs?



def  highest_number_of_wins():
    a=ipl_df['winner'][ipl_df['win_by_runs']>50].value_counts().idxmax()
    return f'highest number of wines{a}'
print(highest_number_of_wins())








