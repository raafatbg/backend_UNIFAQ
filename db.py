# db.py
from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship

SQLALCHEMY_DATABASE_URL="sqlite:///./data.db"
engine=create_engine(SQLALCHEMY_DATABASE_URL,connect_args={"check_same_thread":False})
SessionLocal=sessionmaker(bind=engine,autocommit=False,autoflush=False)
Base=declarative_base()

class Course(Base):
    __tablename__="courses"
    id=Column(Integer,primary_key=True)
    code=Column(String,unique=True,index=True)
    name=Column(String)
    description=Column(Text)
    credits=Column(Integer)
    instructor=Column(String)
    schedule_days=Column(String)
    schedule_time=Column(String)
    start_date=Column(String)
    end_date=Column(String)
    faqs=relationship("FAQ",back_populates="course",cascade="all,delete")
    rules=relationship("KeywordRule",back_populates="course",cascade="all,delete")

class FAQ(Base):
    __tablename__="faqs"
    id=Column(Integer,primary_key=True)
    question=Column(Text,nullable=False)
    answer=Column(Text,nullable=False)
    tags=Column(String)
    course_id=Column(Integer,ForeignKey("courses.id"))
    course=relationship("Course",back_populates="faqs")

class KeywordRule(Base):
    __tablename__="keyword_rules"
    id=Column(Integer,primary_key=True)
    keywords_csv=Column(Text,nullable=False)
    match_type=Column(String,default="any")
    priority=Column(Integer,default=0)
    answer=Column(Text,nullable=False)
    course_id=Column(Integer,ForeignKey("courses.id"))
    course=relationship("Course",back_populates="rules")

def init_db():
    Base.metadata.create_all(bind=engine)
