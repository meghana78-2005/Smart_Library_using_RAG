"""
src/chroma_compat.py
=====================
Compatibility loader for ChromaDB on Windows systems where Application Control
blocks grpc's native DLL (`cygrpc`).

ChromaDB imports `opentelemetry.exporter.otlp.proto.grpc.trace_exporter` at
module import time even when local PersistentClient runs with OpenTelemetry
granularity set to 'none' (the default). If that unused OTel gRPC exporter
cannot be imported, this loader registers a minimal stub so ChromaDB's local
SQLite/HNSW vector store works without disabling Windows security or editing
installed packages.
"""
import os
import sys
import types


def _ensure_otel_grpc_stub_if_blocked() -> None:
    """Install a no-op stub only if the unused OTel gRPC exporter fails to import."""
    mod_name = "opentelemetry.exporter.otlp.proto.grpc.trace_exporter"
    if mod_name in sys.modules:
        return
    try:
        __import__(mod_name)
    except ImportError:
        stub = types.ModuleType(mod_name)

        class _DisabledOTLPSpanExporter:
            def __init__(self, *args, **kwargs):
                raise RuntimeError(
                    "OpenTelemetry gRPC trace exporter is disabled because "
                    "grpc/cygrpc could not be loaded on this system."
                )

        stub.OTLPSpanExporter = _DisabledOTLPSpanExporter
        sys.modules[mod_name] = stub


def load_chromadb():
    """Safely imports and returns the chromadb module for local usage."""
    os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
    _ensure_otel_grpc_stub_if_blocked()
    import chromadb
    return chromadb
