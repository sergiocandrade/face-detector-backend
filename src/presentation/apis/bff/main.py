from fastapi import FastAPI

from presentation.apis.bff.containers import Container
from presentation.apis.bff.exception_handler import register_exception_handlers

from .dependencies import edge_auth
from .routes.edge import detection as edge_detection


container = Container()
container.wire(modules=[edge_auth, edge_detection])

app = FastAPI(title="Face Detector BFF")
register_exception_handlers(app)
app.state.container = container
app.include_router(edge_detection.router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
