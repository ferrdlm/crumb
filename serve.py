import os
from textual_serve.server import Server

port = int(os.environ.get("PORT", 8000))
public_url = os.environ.get("RENDER_EXTERNAL_URL")

server = Server(
    "python main.py",
    host="0.0.0.0",
    port=port,
    public_url=public_url,
    title="crumb",
)
server.serve()
