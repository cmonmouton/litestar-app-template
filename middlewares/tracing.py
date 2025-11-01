from litestar.enums import ScopeType
from litestar.middleware import ASGIMiddleware
from opentelemetry.trace import get_current_span
from litestar.types import ASGIApp, Scope, Receive, Send, Message
from opentelemetry.semconv._incubating.attributes.http_attributes import HTTP_REQUEST_BODY_SIZE

from configs.context import get_context


class OpenTelemetryAttrMiddleware(ASGIMiddleware):
    """
    Middleware to add request + response attributes to the current span.
    """
    # # Apply only to HTTP requests:
    scopes = (ScopeType.HTTP,)

    async def handle(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
        next_app: ASGIApp,
    ) -> None:

        # BEFORE: run before handler
        request_headers = {k.decode(): v.decode() for k, v in scope["headers"]}
        span = get_current_span()

        if span and span.is_recording():
            ctx = get_context()
            span.set_attribute("request.correlation-id", ctx.correlation_id)
            span.set_attribute("request.request-id", ctx.request_id)
            attributes = {
                HTTP_REQUEST_BODY_SIZE: "content-length",
                "http.request.accept": "Accept",
                "http.request.content-type": "Content-Type",
            }
            for attribute, header_name in attributes.items():
                if value := request_headers.get(header_name):
                    span.set_attribute(attribute, value)

        # AFTER: run after handler
        async def send_wrapper(message: Message) -> None:
            if message["type"] == "http.response.start":
                span_inner = get_current_span()
                if span_inner and span_inner.is_recording():
                    span_inner.set_attribute("http.response.status_code", message.get("status"))
                    _attributes = {
                        HTTP_REQUEST_BODY_SIZE: "content-length",
                        "http.request.content-type": "Content-Type",
                    }
                    response_headers = {k.decode(): v.decode() for k, v in message["headers"]}
                    for _attribute, _header_name in _attributes.items():
                        if _value := response_headers.get(_header_name):
                            span.set_attribute(_attribute, _value)

            # forward message
            await send(message)

        # Call the inner application
        await next_app(scope, receive, send_wrapper)