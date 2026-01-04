from fastapi import FastAPI

from app.api.routes.game import router as game_router


def create_app() -> FastAPI:
    app = FastAPI(title="PhraseCrack Backend")
    app.include_router(game_router)
    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    # Run with: uv run python main.py
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)


