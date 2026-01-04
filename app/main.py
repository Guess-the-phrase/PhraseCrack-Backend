from fastapi import FastAPI

from app.api.routes.game import router as game_router


def create_app() -> FastAPI:
    app = FastAPI(title="PhraseCrack Backend")
    app.include_router(game_router)
    return app


app = create_app()


