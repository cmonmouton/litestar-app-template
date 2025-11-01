from litestar.contrib.opentelemetry import OpenTelemetryConfig

from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace import set_tracer_provider
from opentelemetry.sdk.resources import SERVICE_NAME, Resource

from configs.context import get_context


def initialize_client_tracing():
    """ All HTTPx clients will automatically trace requests. """

    HTTPXClientInstrumentor().instrument(
        async_request_hook=async_request_hook,
        async_response_hook=async_response_hook
    )

def initialize_tracer() -> OpenTelemetryConfig:
    # 1. Set up OTLP exporter to local collector
    otlp_exporter = OTLPSpanExporter(endpoint="http://localhost:4317", insecure=True)

    # 2. Configure tracer provider
    resource = Resource(attributes={SERVICE_NAME: "litestar-otel-app"})
    provider = TracerProvider(resource=resource)
    processor = BatchSpanProcessor(otlp_exporter)
    provider.add_span_processor(processor)
    set_tracer_provider(provider)

    # 3. OpenTelemetry plugin
    return OpenTelemetryConfig(tracer_provider=provider)


async def async_request_hook(span, request):
    ctx = get_context()

    tracing_headers = {}
    TraceContextTextMapPropagator().inject(tracing_headers)
    request.headers.update(tracing_headers)

    if span and span.is_recording():
        span.set_attribute("correlation-id", ctx.correlation_id)
        span.set_attribute("data-partition-id", ctx.partition_id)

async def async_response_hook(span, request, response):
    # method, url, headers, stream, extensions = request
    status_code, headers, stream, extensions = response
    pass