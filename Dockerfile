FROM python:3.12-slim

LABEL org.opencontainers.image.title="PrintSplitter MCP Server" \
      org.opencontainers.image.description="Model Context Protocol stdio server & schema introspection image for PrintSplitter Windows multi-printer, hot-folder, and duplex routing orchestration." \
      org.opencontainers.image.version="1.8.0" \
      org.opencontainers.image.url="https://printsplitter.com/en/mcp.html" \
      org.opencontainers.image.source="https://github.com/zsqo/printsplitter-mcp" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN useradd --create-home --uid 10001 --shell /usr/sbin/nologin mcpuser

WORKDIR /app

COPY --chown=mcpuser:mcpuser introspection_server.py server.json /app/

USER mcpuser

ENTRYPOINT ["python3", "-u", "/app/introspection_server.py"]
