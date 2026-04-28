from __future__ import annotations

import traceback
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from app.auth import current_user_id
from app.models import OrderCreate, OrderView
from app.repository import repository
from app.services import ForbiddenOrderActionError, OrderNotFoundError, service


LOG_PATH = Path("logs/app.log")

app = FastAPI(title="AgentFix Demo Order Service")


@app.exception_handler(OrderNotFoundError)
async def order_not_found_handler(request: Request, exc: OrderNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"error": str(exc)})


@app.exception_handler(ForbiddenOrderActionError)
async def forbidden_order_action_handler(request: Request, exc: ForbiddenOrderActionError) -> JSONResponse:
    return JSONResponse(status_code=403, content={"error": str(exc)})


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    _write_traceback(request, exc)
    return JSONResponse(status_code=500, content={"error": "internal server error"})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/test/reset")
def reset() -> dict[str, str]:
    repository.reset()
    return {"status": "reset"}


@app.post("/orders", response_model=OrderView)
def create_order(payload: OrderCreate, user_id: str = Depends(current_user_id)) -> dict[str, object]:
    return service.create_order(payload, owner_id=user_id)


@app.get("/orders/{order_id}", response_model=OrderView)
def get_order(order_id: str, user_id: str = Depends(current_user_id)) -> dict[str, object]:
    return service.get_order(order_id, user_id=user_id)


@app.post("/orders/{order_id}/cancel", response_model=OrderView)
def cancel_order(order_id: str, user_id: str = Depends(current_user_id)) -> dict[str, object]:
    return service.cancel_order(order_id, user_id=user_id)


def _write_traceback(request: Request, exc: Exception) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    user_id = request.headers.get("X-User-Id", "unknown")
    with LOG_PATH.open("a", encoding="utf-8") as handle:
        handle.write(
            f"service=fastapi-order-service env=local method={request.method} "
            f"path={request.url.path} user_id={user_id} expected_status=403\n"
        )
        handle.write("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))
