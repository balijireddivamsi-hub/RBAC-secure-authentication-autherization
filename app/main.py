from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import settings
from app.database.connection import create_database_tables
from app.apps.users.routes.user_routes import router as user_router
from app.apps.authentication.routes.auth_routes import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    #application startup
    create_database_tables()

    print("Database tables Created Successfully")
    yield
    #application shutdown
    print("Application shutdown")

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
    lifespan=lifespan
)
#regiser user routes
app.include_router(user_router)
app.include_router(auth_router)


@app.get("/")
def home():
    return{"msg":"Welcome Role-based Access control authentication and autherization appliaction"}