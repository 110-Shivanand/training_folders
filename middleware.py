from fastapi import FastAPI
from fastapi.requests import Request
app = FastAPI()

# Custom middleware
@app.middleware("http")
async def demo_mw(request: Request, call_next):
    print("Middleware, Before request")
    response = await call_next(request)  # Pass request to the next process
    print("Middleware, After response")
    return response

# A test route
@app.get("/")
def home():
    return {"message": "Hello, FastAPI with Middleware!"}