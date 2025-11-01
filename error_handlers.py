from litestar import MediaType, Request, Response
from litestar.exceptions import ValidationException


def router_handler_exception_handler(request: Request, exc: ValidationException) -> Response:
    return Response(
        content={"error": "validation error", "path": request.url.path},
        status_code=400,
    )

def internal_server_error_handler(request: Request, exc: Exception) -> Response:
    return Response(media_type=MediaType.TEXT,
                    content=f"server error: {exc}",
                    status_code=500,
    )