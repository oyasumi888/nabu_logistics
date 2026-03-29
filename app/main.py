from fastapi import FastAPI

from app.api.users import router as users_router

app = FastAPI(title="Nabu Logistics API")


@app.get("/")
async def root():
    return {"status": "ok", "message": "Nabu Logistics API"}


app.include_router(users_router, prefix="/api/users", tags=["Users"])
