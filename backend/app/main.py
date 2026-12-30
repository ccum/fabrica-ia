from fastapi import FastAPI

from app.movimientos import Almacen, router


def crear_app() -> FastAPI:
    app = FastAPI(title="API de la fábrica")
    app.state.almacen = Almacen()
    app.include_router(router)

    @app.get("/api/salud")
    def salud() -> dict[str, str]:
        return {"estado": "ok"}

    return app


app = crear_app()
