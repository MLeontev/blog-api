from fastapi import FastAPI

app = FastAPI(title="Library API")


@app.get("/")
async def root():
    return {"message": "Hello from library-api!"}
