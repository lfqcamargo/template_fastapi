from fastapi import FastAPI

from src.main.routes import auth_routes, user_routes
from src.models.postgre.settings.connection import db_connection_handler


def create_server():
    """
    Create server
    """
    app = FastAPI()

    db_connection_handler.connect_to_db()

    @app.get("/")
    def root():
        return {"message": "API is running", "docs": "/docs"}

    app.include_router(auth_routes.router)
    app.include_router(user_routes.router)

    return app
