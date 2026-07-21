import time

try:
    from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
    PROMETHEUS_AVAILABLE = True
except ImportError:
    PROMETHEUS_AVAILABLE = False

if PROMETHEUS_AVAILABLE:
    REQUEST_COUNTER = Counter("router_requests_total", "Total inference requests processed", ["engine", "protocol", "status"])
    LATENCY_HISTOGRAM = Histogram("router_inference_latency_seconds", "Inference latency in seconds", ["engine", "protocol"], buckets=[0.005, 0.01, 0.015, 0.02, 0.03, 0.05, 0.1, 0.25, 0.5])
    MODEL_LOAD_TIME = Gauge("router_model_load_seconds", "Time taken to load model into memory", ["engine"])
    COLD_START_TIME = Gauge("router_cold_start_seconds", "Total container cold start duration")
else:
    REQUEST_COUNTER = None
    LATENCY_HISTOGRAM = None
    MODEL_LOAD_TIME = None
    COLD_START_TIME = None

def record_metrics(engine: str, protocol: str, latency_sec: float, status: str = "success"):
    if PROMETHEUS_AVAILABLE:
        REQUEST_COUNTER.labels(engine=engine, protocol=protocol, status=status).inc()
        LATENCY_HISTOGRAM.labels(engine=engine, protocol=protocol).observe(latency_sec)

def get_prometheus_metrics():
    if PROMETHEUS_AVAILABLE:
        return generate_latest(), CONTENT_TYPE_LATEST
    return b"# prometheus_client library not installed\n", "text/plain"
