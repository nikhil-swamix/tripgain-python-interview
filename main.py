

from fastapi import FastAPI
import pandas as pd
from llp import generate_code
from pydantic import BaseModel

app = FastAPI(title="IPL Data Analysis API", version="1.0")


try:
    df = pd.read_csv("ipl_df.csv")  
    print(" Dataset loaded successfully with", len(df), "rows.")
except Exception as e:
    raise RuntimeError(f" Error loading dataset: {e}")


class BaseQuery(BaseModel):
    question: str


@app.post("/ask")
def ask(query: BaseQuery):
    q = query.question
    columns = df.columns.to_list()

    
    code = generate_code(q, columns)

    print("\n Generated Code:\n", code)  

    
    try:
        local_vars = {"df": df.copy()}
        c = compile(code, "<string>", "exec")
        exec(c, {}, local_vars)
        result = local_vars.get("result", "Code executed but no variable named 'result' was returned.")
    except Exception as e:
        result = f"Error executing generated code: {e}"

    
    return {
        "question": q,
        "generated_code": code,
        "result": str(result)
    }


