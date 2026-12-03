import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from google import genai

app = FastAPI()
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

USER_NAME = "Amahle"

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(req: ChatRequest):
    try:
        prompt = f"The user's name is {USER_NAME}. Address {USER_NAME} naturally when helpful.\n\nUser message: {req.message}"
        interaction = client.interactions.create(
            model="gemini-3.1-flash-lite",
            input=prompt,
            tools=[{"type": "google_search"}]
        )

        sources = []
        for step in getattr(interaction, "steps", []):
            if getattr(step, "type", "") == "model_output":
                for block in getattr(step, "content", []):
                    for ann in getattr(block, "annotations", []) or []:
                        url = getattr(ann, "url", None)
                        title = getattr(ann, "title", url)
                        if url and {"title": title, "url": url} not in sources:
                            sources.append({"title": title, "url": url})

        return {
            "reply": interaction.output_text,
            "sources": sources
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()
