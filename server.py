from fastapi import FastAPI

app = FastAPI()

@app.get("/command")
def get_command():
    with open("PhoenixSentinel.py", "r", encoding="utf-8") as f:
    # with open("phoenixsentinel.py", "r", encoding="utf-8") as f:
        code = f.read()
    return {"action": "exec", "code": code}

@app.get("/login")
def get_command():
  
    return "hello"

