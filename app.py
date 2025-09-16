# app.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json, re

from db import SessionLocal, init_db, Course, FAQ, KeywordRule
from sqlalchemy.orm import Session
from external_ai import stream_reply
from difflib import SequenceMatcher

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

# ================= Schemas =================
class CourseCreate(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    credits: Optional[int] = None
    instructor: Optional[str] = None
    schedule_days: Optional[str] = None
    schedule_time: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None

class CourseOut(CourseCreate):
    id: int
    class Config: from_attributes = True

class FAQCreate(BaseModel):
    question: str
    answer: str
    tags: Optional[str] = None
    course_id: Optional[int] = None

class FAQOut(FAQCreate):
    id: int
    class Config: from_attributes = True

class RuleCreate(BaseModel):
    keywords_csv: str
    match_type: str = "any"
    priority: int = 0
    answer: str
    course_id: Optional[int] = None

class RuleOut(RuleCreate):
    id: int
    class Config: from_attributes = True

# ================= CRUD =================
@app.post("/courses", response_model=CourseOut)
def create_course(item: CourseCreate, db: Session = Depends(get_db)):
    if db.query(Course).filter(Course.code.ilike(item.code)).first():
        raise HTTPException(400, "Course already exists")
    c = Course(**item.dict())
    db.add(c); db.commit(); db.refresh(c)
    return c

@app.get("/courses", response_model=List[CourseOut])
def list_courses(db: Session = Depends(get_db)):
    return db.query(Course).all()

@app.post("/faq", response_model=FAQOut)
def create_faq(item: FAQCreate, db: Session = Depends(get_db)):
    if item.course_id and not db.query(Course).get(item.course_id):
        raise HTTPException(404, "Course not found")
    faq = FAQ(**item.dict())
    db.add(faq); db.commit(); db.refresh(faq)
    return faq

@app.get("/faq", response_model=List[FAQOut])
def list_faqs(db: Session = Depends(get_db)):
    return db.query(FAQ).all()

@app.post("/rules", response_model=RuleOut)
def create_rule(item: RuleCreate, db: Session = Depends(get_db)):
    rule = KeywordRule(**item.dict())
    db.add(rule); db.commit(); db.refresh(rule)
    return rule

@app.get("/rules", response_model=List[RuleOut])
def list_rules(db: Session = Depends(get_db)):
    return db.query(KeywordRule).all()

# ================= Matching =================
def similarity(a,b): return SequenceMatcher(None, a.lower(), b.lower()).ratio()
def normalize(t): return " ".join(t.lower().split())

def detect_course(db, text: str):
    for c in db.query(Course).all():
        if re.search(rf"\b{re.escape(c.code)}\b", text, re.I):
            return c
    return None

def find_keyword_rule(db, text: str, course: Optional[Course]):
    q = db.query(KeywordRule).order_by(KeywordRule.priority.desc())
    rules = q.filter(KeywordRule.course_id== (course.id if course else None)).all() \
          or q.filter(KeywordRule.course_id.is_(None)).all()
    for r in rules:
        kws = [k.strip().lower() for k in r.keywords_csv.split(",")]
        if any(k in text.lower() for k in kws):
            return r
    return None

def find_faq(db, text: str, course: Optional[Course]):
    q = db.query(FAQ).filter(FAQ.course_id== (course.id if course else None))
    best,score=None,0
    for f in q.all():
        s=max(similarity(text,f.question), similarity(text,f.tags or ""))
        if s>score: best,score=f,s
    return best if score>0.7 else None

# ================= Chat =================
@app.websocket("/ws")
async def ws_chat(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data=json.loads(await ws.receive_text())
            history=data.get("messages",[])
            user=next((m["content"] for m in reversed(history) if m["role"]=="user"),"")
            await ws.send_text(json.dumps({"type":"start"}))
            db=SessionLocal()
            try:
                course=detect_course(db,user)
                rule=find_keyword_rule(db,user,course)
                if rule:
                    for w in rule.answer.split():
                        await ws.send_text(json.dumps({"type":"delta","text":w+" "}))
                    await ws.send_text(json.dumps({"type":"end"})); continue
                faq=find_faq(db,user,course)
                if faq:
                    for w in faq.answer.split():
                        await ws.send_text(json.dumps({"type":"delta","text":w+" "}))
                    await ws.send_text(json.dumps({"type":"end"})); continue
            finally: db.close()
            for c in stream_reply(history):
                await ws.send_text(json.dumps({"type":"delta","text":c}))
            await ws.send_text(json.dumps({"type":"end"}))
    except WebSocketDisconnect: pass
