from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from brain import ask_fast

app = FastAPI()

templates = Jinja2Templates(directory="templates")


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def home():
    return {"status": "Sweety online"}


@app.get("/chat", response_class=HTMLResponse)
def chat_page(request: Request):
    return templates.TemplateResponse(
        "chat.html",
        {"request": request}
    )


@app.post("/chat")
def chat_api(data: ChatRequest):

    reply = ask_fast([
        {"role": "user", "content": data.message}
    ])

    return {"reply": reply}