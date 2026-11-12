from fastapi import FastAPI

app = FastAPI(title="Blog API")


@app.get("/")
async def root():
    return {"message": "Hello from blog-api!"}
