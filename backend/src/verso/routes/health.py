from sanic import Blueprint, Request, json
from sanic.response import JSONResponse
from sanic.response import JSONResponse


bp = Blueprint("health")


@bp.get("/health")
async def health(request: Request) -> JSONResponse:
    return json({"status": "ok"})