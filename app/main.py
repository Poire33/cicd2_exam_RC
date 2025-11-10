# app/main.py
from typing import Optional

from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String
from sqlalchemy import insert, select, update, delete

from app.database import engine, SessionLocal
from app.models import Base
#from app.schemas import 

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (dev/exam). Prefer Alembic in production.
    engine = create_engine("sqlite:///:memory:", echo=True)
    metadata = MetaData()

    customers = Table(
        "customers",
        metadata,
        Column("id", Integer, primary_key = True),
        Column("name", String, constr(min_length=1, max_length=100)),
        Column("email", EmailStr, UniqueConstraint),
        Column("customer_since", Integer, conint(ge=2000, le=2100)),
    )

    orders = Table(
        "orders",
        metadata,
        Column("id", Integer, primary_key = True),
        Column("order_number", Integer, UniqueConstraint, conint(ge=3, le=20)),
        Column("total_cents", Integer, conint(ge=1, le=1000000)),
        Column("customer_id", Integer, ForeignKey("customers.id")),
    )
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)

def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except:
        db.rollback()
        raise
    finally:
        db.close()


# ---- Health ----
@app.get("/health")
def health():
    return {"status": "ok"}

