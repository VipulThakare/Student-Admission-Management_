from types import TracebackType

from fastapi import FastAPI

from app.config import settings
from app.database import engine, init_db
from app.exceptions import register_exception_handlers
from app.routers.students import router as students_router


class AppLifespan:
    def __init__(self, _app: FastAPI) -> None:
        self._app = _app

    async def __aenter__(self) -> None:
        init_db()

    async def __aexit__(
        self,
        _exc_type: type[BaseException] | None,
        _exc_val: BaseException | None,
        _exc_tb: TracebackType | None,
    ) -> None:
        engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "REST API for managing student admissions built with FastAPI, "
        "Pydantic, SQLAlchemy ORM, and SQLite."
    ),
    lifespan=AppLifespan,
)

register_exception_handlers(app)
app.include_router(students_router)


@app.get("/health", tags=["Health"], summary="Check API health status")
def health_check() -> dict[str, str]:
    return {"status": "ok"}