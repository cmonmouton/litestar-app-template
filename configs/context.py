import contextvars
from msgspec import Struct


class ServiceContext(Struct):
    partition_id: str | None = None
    request_id: str | None = None
    correlation_id: str | None = None
    token: str | None = None


# required to store context of incoming requests
__my_ctx_var__: contextvars.ContextVar[ServiceContext] = contextvars.ContextVar("_internal_cxt_var")


def get_context():
    try:
        return __my_ctx_var__.get()
    except LookupError:
        return None
