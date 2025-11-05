import uvicorn

from src.main.server.app import create_server

app = create_server()

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
