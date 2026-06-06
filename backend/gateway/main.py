import httpx
from fastapi import FastAPI, Request, Response

SERVICE_MAP = {
    "/auth": "http://auth-service:8001",
    "/books": "http://book-service:8002",
    "/rentals": "http://rental-service:8003",
}

app = FastAPI(title="API Gateway", version="0.1.0")


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy(request: Request, path: str):
    for prefix, target_url in SERVICE_MAP.items():
        stripped = prefix.lstrip("/")
        if path.startswith(stripped) or path == stripped:
            full_url = f"{target_url}/{path}"

            body = await request.body()
            headers = dict(request.headers)
            headers.pop("host", None)

            async with httpx.AsyncClient() as client:
                resp = await client.request(
                    method=request.method,
                    url=full_url,
                    headers=headers,
                    content=body,
                    params=request.query_params,
                )
                return Response(
                    content=resp.content,
                    status_code=resp.status_code,
                    headers=dict(resp.headers),
                )

    return {"detail": "Route not found"}
