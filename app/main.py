from fastapi import FastAPI

app = FastAPI(title="API Inventaire")


@app.get("/health")
def health_check():
    return {"status": "ok"}
