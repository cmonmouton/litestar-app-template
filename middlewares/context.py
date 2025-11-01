import uuid
from litestar import Request
from litestar.types import ASGIApp, Scope, Receive, Send

from configs.context import ServiceContext, __my_ctx_var__


def context_middleware(app: ASGIApp) -> ASGIApp:
    async def my_middleware(scope: Scope, receive: Receive, send: Send) -> None:
        current_ctx = ServiceContext()
        token = __my_ctx_var__.set(current_ctx)
        request = Request(scope)

        current_ctx.partition_id = request.headers.get("data-partition-id")
        current_ctx.request_id = request.headers.get("request-id", str(uuid.uuid4()))
        current_ctx.correlation_id = request.headers.get("correlation-id", str(uuid.uuid4()))
        current_ctx.token = request.headers.get("Authorization")
        try:
            await app(scope, receive, send)
        finally:
            __my_ctx_var__.reset(token)

    return my_middleware