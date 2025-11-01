import httpx

from litestar import Litestar, get
from litestar.exceptions import ValidationException
from litestar.contrib.opentelemetry import OpenTelemetryPlugin
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR

from configs.logging import logging_config, logging_middleware_config
from configs.tracing import initialize_tracer, initialize_client_tracing
from controllers.user import UserController
from error_handlers import router_handler_exception_handler, internal_server_error_handler
from middlewares.context import context_middleware
from middlewares.tracing import OpenTelemetryAttrMiddleware


def on_start_up(_app: Litestar) -> None:
    initialize_client_tracing()

    aclient = httpx.AsyncClient()
    _app.state.async_client = aclient


async def on_shutdown(_app: Litestar) -> None:
    if getattr(_app.state, "async_client", None):
        await _app.state.async_client.aclose()


@get("/")
async def health() -> dict[str, str]:
    """Handler function that returns a greeting dictionary."""
    return {
        "healthy": "OK",
        # "settings": get_settings(),
    }


app = Litestar(
    [
        health,
        UserController
    ],
    on_startup=[on_start_up],
    on_shutdown=[on_shutdown],
    logging_config=logging_config,
    middleware=[
        context_middleware,
        OpenTelemetryAttrMiddleware(),
        logging_middleware_config.middleware
    ],
    plugins=[
        OpenTelemetryPlugin(initialize_tracer())
    ],
    exception_handlers={
        ValidationException: router_handler_exception_handler,
        HTTP_500_INTERNAL_SERVER_ERROR: internal_server_error_handler
    },
)