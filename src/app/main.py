from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
from fastapi.responses import HTMLResponse, JSONResponse

from .db import init_db
from .models import (
    ChatRequest,
    ChatResponse,
    ManuscriptCreate,
    ConditionCreate,
    TreatmentPlanCreate,
)
from .conversation import ConversationEngine
from . import repository as repo


engine = ConversationEngine()


@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(
    title="ManuscriptCare",
    version="1.0.0",
    description=(
        "Group 49 Conversational Rare-Manuscript "
        "Conservation Treatment Tracker"
    ),
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    return JSONResponse(
        status_code=422,
        content={
            "action_status": "REJECTED",
            "message": (
                "Request validation failed. "
                "Check the required fields and message length."
            ),
        },
    )


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "ManuscriptCare",
    }


@app.get("/", response_class=HTMLResponse)
def home():
    return HTMLResponse(
        '''<!doctype html>
<html>
<head>
<title>ManuscriptCare</title>
<style>
body{
    font-family:Arial;
    max-width:900px;
    margin:40px auto;
    background:#f5f6f8
}
#chat{
    background:white;
    border:1px solid #ddd;
    border-radius:12px;
    padding:20px;
    min-height:350px
}
.u{
    margin:12px 0;
    text-align:right
}
.a{
    margin:12px 0
}
.bubble{
    display:inline-block;
    padding:10px 14px;
    border-radius:10px;
    max-width:75%
}
.u .bubble{
    background:#dbeafe
}
.a .bubble{
    background:#eee
}
.row{
    display:flex;
    gap:10px;
    margin-top:15px
}
input{
    flex:1;
    padding:12px;
    border:1px solid #bbb;
    border-radius:8px
}
button{
    padding:12px 18px;
    border:0;
    border-radius:8px;
    background:#111827;
    color:white
}
</style>
</head>

<body>

<h1>ManuscriptCare</h1>

<p>
Group 49 — Rare-Manuscript Conservation Treatment Tracker
</p>

<div id="chat"></div>

<div class="row">
    <input
        id="msg"
        placeholder="Try: Register RM104"
    />
    <button onclick="send()">Send</button>
</div>

<script>
const sid='demo-'+Math.random().toString(36).slice(2);
const chat=document.getElementById('chat');

function add(c,t){
    const d=document.createElement('div');
    d.className=c;

    const b=document.createElement('span');
    b.className='bubble';
    b.textContent=t;

    d.appendChild(b);
    chat.appendChild(d);
    chat.scrollTop=chat.scrollHeight;
}

async function send(){
    const i=document.getElementById('msg');
    const m=i.value.trim();

    if(!m){
        return;
    }

    add('u',m);
    i.value='';

    const r=await fetch('/chat',{
        method:'POST',
        headers:{
            'Content-Type':'application/json'
        },
        body:JSON.stringify({
            session_id:sid,
            message:m
        })
    });

    const j=await r.json();

    add(
        'a',
        j.response || j.message || 'Request rejected.'
    );
}
</script>

</body>
</html>'''
    )


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    return engine.handle(
        request.session_id,
        request.message,
    )


@app.post("/manuscripts")
def create_manuscript(request: ManuscriptCreate):
    obj, status = repo.create_manuscript(
        request.manuscript_id,
        request.title,
        request.collection,
    )

    return {
        "action_status": status,
        "data": obj,
    }


@app.post("/conditions")
def condition(request: ConditionCreate):
    obj, status = repo.record_condition(
        request.manuscript_id,
        request.description,
        request.severity,
        request.assessed_by,
    )

    return {
        "action_status": status,
        "data": obj,
    }


@app.post("/treatment-plans")
def treatment_plan(request: TreatmentPlanCreate):
    obj, status = repo.create_plan(
        request.manuscript_id,
        request.description,
    )

    return {
        "action_status": status,
        "data": obj,
    }


@app.get("/manuscripts/{manuscript_id}")
def status(manuscript_id: str):
    obj = repo.get_manuscript(manuscript_id)

    if not obj:
        return {
            "action_status": "FAILED",
            "message": "Manuscript not found",
        }

    return obj