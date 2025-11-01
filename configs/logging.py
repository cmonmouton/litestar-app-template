from litestar.logging import LoggingConfig
from litestar.middleware.logging import LoggingMiddlewareConfig


logging_config = LoggingConfig(
    root={"level": "INFO", "handlers": ["queue_listener"]},
    formatters={
        "standard": {"format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"}
    },
    log_exceptions="always",
)

logging_middleware_config = LoggingMiddlewareConfig(
    # path à exclure
    exclude= [],
    # ne pas afficher le body
    response_log_fields=["status_code", "cookies", "headers"]
)