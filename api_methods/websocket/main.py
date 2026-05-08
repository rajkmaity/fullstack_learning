from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

active_connections = []


@app.get("/")
async def home():
    return FileResponse("static/index.html")


@app.websocket("/ws/chat/{username}")
async def chat(websocket: WebSocket, username: str):
    await websocket.accept()
    active_connections.append(websocket)

    await broadcast({
        "type": "system",
        "message": "{} joined the chat".format(username)
    })

    try:
        while True:
            text = await websocket.receive_text()

            await broadcast({
                "type": "chat",
                "username": username,
                "message": text
            })

    except WebSocketDisconnect:
        if websocket in active_connections:
            active_connections.remove(websocket)

        await broadcast({
            "type": "system",
            "message": "{} left the chat".format(username)
        })


async def broadcast(data: dict):
    disconnected = []

    for connection in active_connections:
        try:
            await connection.send_json(data)
        except Exception:
            disconnected.append(connection)

    for connection in disconnected:
        if connection in active_connections:
            active_connections.remove(connection)
            
            
            