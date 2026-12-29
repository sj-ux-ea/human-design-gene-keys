"""Cloud Run staging entry point. Supply the exact service hostname after deployment."""
import os
import re

import uvicorn

from chart_mcp import mcp


def create_app():
    host = os.getenv("ATLAS_SERVICE_HOST", "")
    security = mcp.settings.transport_security
    if host:
        if not re.fullmatch(r"[a-z0-9-]+(?:[.][a-z0-9-]+)*[.]run[.]app", host):
            raise ValueError("Expected a Cloud Run hostname without a scheme or path")
        security.allowed_hosts.extend([host, host + ":443"])
        security.allowed_origins.extend(["https://" + host, "https://chatgpt.com"])
    return mcp.streamable_http_app()


if __name__ == "__main__":
    uvicorn.run(create_app(), host="0.0.0.0", port=int(os.getenv("PORT", "8080")),
                access_log=False, proxy_headers=False)
