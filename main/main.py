from fastapi import FastAPI
import pandas as pd
import numpy as np
from prompt import generate_code
from pydantic import BaseModel

app = FastAPI()
data = None
df = pd.read_csv('./Match.csv')
print(df)

class BaseQuery(BaseModel):
    question: str

@app.get('/')
def home():
    global data
    data = pd.read_csv('https://raw.githubusercontent.com/MainakRepositor/Datasets/refs/heads/master/IPL/matches.csv')
    data.drop('id', axis=1, inplace=True)
    data.drop('umpire3', axis=1, inplace=True)
    data.fillna('unknown', inplace=True)
    data['date'] = pd.to_datetime(data['date'], format='%d-%m-%Y')
    data.sort_values('date', inplace=True)
    data.drop_duplicates(inplace=True)
    data['loser'] = np.where(data['winner'] != data['team1'], data['team1'], data['team2'])
    data['year'] = data['date'].dt.year
    data.to_csv('Match.csv', index=False)
    return data.to_dict(orient='records')

@app.post('/ask') 
def ask(query: BaseQuery):
    q = query.question
    columns = df.columns.to_list()
    code = generate_code(q, columns)

    c = compile(code, '<string>', 'exec')
    local_vars = {'df': df.copy()}
    exec(c, {}, local_vars)
    result = local_vars.get('result', "code executed but no variable named 'result' was returned.")

    return {
        'question': q,
        'generated_code': code,
        'result': str(result)
    }
