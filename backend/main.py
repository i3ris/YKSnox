from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, Column, Integer, Float, Date, String, ForeignKey, func, and_, desc
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from pydantic import BaseModel
from datetime import date, timedelta
from typing import List, Optional
import os
import random

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./yks.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- DATABASE MODELS ---

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    email = Column(String(100), unique=True, index=True)
    password = Column(String(100))
    exams = relationship("Exam", back_populates="user", cascade="all, delete-orphan")

class Exam(Base):
    __tablename__ = "exams"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    exam_date = Column(Date, default=date.today)
    total_net = Column(Float, default=0.0)
    created_at = Column(Date, default=date.today)
    user = relationship("User", back_populates="exams")
    subjects = relationship("ExamSubject", back_populates="exam", cascade="all, delete-orphan")

class ExamSubject(Base):
    __tablename__ = "exam_subjects"
    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id"))
    subject_name = Column(String(50))
    net = Column(Float, default=0.0)
    exam = relationship("Exam", back_populates="subjects")

class Note(Base):
    __tablename__ = "notes"
    id = Column(Integer, primary_key=True, index=True)
    content = Column(String(500))
    created_at = Column(Date, default=date.today)

# Create tables
Base.metadata.create_all(bind=engine)

# --- PYDANTIC MODELS ---

class SubjectBase(BaseModel):
    subject_name: str
    net: float

class ExamCreate(BaseModel):
    exam_date: date
    subjects: List[SubjectBase]

class ExamResponse(BaseModel):
    id: int
    exam_date: date
    total_net: float
    subjects: List[SubjectBase]
    class Config:
        from_attributes = True

class AnalyticsResponse(BaseModel):
    deneme_sayisi: int
    genel_ortalama: float
    en_zayif_ders: str
    en_guclu_ders: str
    son_30_gun_ortalama: float

class NoteCreate(BaseModel):
    content: str

class NoteResponse(BaseModel):
    id: int
    content: str
    created_at: date
    class Config:
        from_attributes = True

# --- FASTAPI APP ---

app = FastAPI(title="YKSnox API", version="2.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- ENDPOINTS ---

@app.post("/api/denemeler", response_model=ExamResponse)
def create_exam(data: ExamCreate, db: Session = Depends(get_db)):
    total_net = sum(s.net for s in data.subjects)
    db_exam = Exam(user_id=1, exam_date=data.exam_date, total_net=total_net)
    db.add(db_exam)
    db.commit()
    db.refresh(db_exam)
    for s in data.subjects:
        db_sub = ExamSubject(exam_id=db_exam.id, subject_name=s.subject_name, net=s.net)
        db.add(db_sub)
    db.commit()
    db.refresh(db_exam)
    return db_exam

@app.get("/api/denemeler", response_model=List[ExamResponse])
def get_exams(min_net: Optional[float] = None, date_start: Optional[date] = None, date_end: Optional[date] = None, db: Session = Depends(get_db)):
    query = db.query(Exam)
    if min_net: query = query.filter(Exam.total_net >= min_net)
    if date_start: query = query.filter(Exam.exam_date >= date_start)
    if date_end: query = query.filter(Exam.exam_date <= date_end)
    return query.order_by(desc(Exam.exam_date)).all()

@app.delete("/api/denemeler/{id}")
def delete_exam(id: int, db: Session = Depends(get_db)):
    exam = db.query(Exam).filter(Exam.id == id).first()
    if exam:
        db.delete(exam)
        db.commit()
    return {"status": "success"}

@app.get("/api/analytics", response_model=AnalyticsResponse)
def get_analytics(db: Session = Depends(get_db)):
    exams = db.query(Exam).all()
    if not exams: return AnalyticsResponse(deneme_sayisi=0, genel_ortalama=0, en_zayif_ders="-", en_guclu_ders="-", son_30_gun_ortalama=0)
    avg_total = db.query(func.avg(Exam.total_net)).scalar() or 0
    thirty_days_ago = date.today() - timedelta(days=30)
    avg_30_days = db.query(func.avg(Exam.total_net)).filter(Exam.exam_date >= thirty_days_ago).scalar() or 0
    subject_stats = db.query(ExamSubject.subject_name, func.avg(ExamSubject.net)).group_by(ExamSubject.subject_name).all()
    en_guclu = max(subject_stats, key=lambda x: x[1])[0] if subject_stats else "-"
    en_zayif = min(subject_stats, key=lambda x: x[1])[0] if subject_stats else "-"
    return AnalyticsResponse(deneme_sayisi=len(exams), genel_ortalama=round(float(avg_total), 2), en_zayif_ders=en_zayif, en_guclu_ders=en_guclu, son_30_gun_ortalama=round(float(avg_30_days), 2))

@app.get("/api/analytics/chart")
def get_chart(db: Session = Depends(get_db)):
    exams = db.query(Exam).order_by(Exam.exam_date).all()
    return {"tarihler": [e.exam_date.isoformat() for e in exams], "toplam": [e.total_net for e in exams]}

# --- NEW: NOTES & QUOTES ---

MOTIVATION_QUOTES = [
    "Bugün attığın her adım, yarınki başarının temelidir.",
    "Zorluklar, başarının değerini artıran süslerdir.",
    "Bırakma! En çok canın yandığında sona en yakınsındır.",
    "Gelecek, bugünden ona hazırlananlarındır.",
    "Başarı, her gün tekrarlanan küçük çabaların toplamıdır.",
    "Hayallerine giden yol, disiplinden geçer.",
    "Odaklan, çalış ve asla pes etme. Sonuç alacaksın!"
]

@app.get("/api/motivation")
def get_quote():
    return {"quote": random.choice(MOTIVATION_QUOTES)}

@app.get("/api/notes", response_model=List[NoteResponse])
def get_notes(db: Session = Depends(get_db)):
    return db.query(Note).order_by(desc(Note.id)).limit(10).all()

@app.post("/api/notes", response_model=NoteResponse)
def create_note(note: NoteCreate, db: Session = Depends(get_db)):
    db_note = Note(content=note.content)
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note

@app.delete("/api/notes/{id}")
def delete_note(id: int, db: Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == id).first()
    if note:
        db.delete(note)
        db.commit()
    return {"status": "success"}

# --- SYSTEM ---

# Alarm sounds
alarm_path = os.path.join(os.path.dirname(__file__), "..", "alarm")
if os.path.exists(alarm_path):
    app.mount("/alarm", StaticFiles(directory=alarm_path), name="alarm")

@app.on_event("startup")
def startup():
    db = SessionLocal()
    if not db.query(User).filter(User.id == 1).first():
        user = User(id=1, name="YKS Ogrencisi", email="ogrenci@yksnox.com", password="123")
        db.add(user)
        db.commit()
    db.close()

frontend_path = "/app/static"
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
else:
    local_frontend = os.path.join(os.path.dirname(__file__), "..", "frontend")
    if os.path.exists(local_frontend):
        app.mount("/", StaticFiles(directory=local_frontend, html=True), name="frontend")
