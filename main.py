import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI()

clients = {}
panel = None

@app.websocket("/ws/{client_id}")
async def ws_endpoint(ws: WebSocket, client_id: str):
    global panel
    await ws.accept()

    if client_id == "panel":
        panel = ws
    else:
        clients[client_id] = ws
        if panel:
            await panel.send_text(json.dumps({"type": "online", "id": client_id, "status": True}))

    try:
        while True:
            data = await ws.receive_text()
            if client_id == "panel":
                msg = json.loads(data)
                target = msg.get("target")
                if target in clients:
                    await clients[target].send_text(data)
            else:
                if panel:
                    await panel.send_text(json.dumps({"type": "response", "id": client_id, "data": data}))
    except WebSocketDisconnect:
        if client_id == "panel":
            panel = None
        else:
            clients.pop(client_id, None)
            if panel:
                await panel.send_text(json.dumps({"type": "online", "id": client_id, "status": False}))

@app.get("/")
async def index():
    return HTMLResponse("<h1>RAT Server OK</h1>")