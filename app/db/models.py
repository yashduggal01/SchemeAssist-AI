from datetime import date, datetime
from decimal import Decimal
from typing import Any
from pgvector.sqlalchemy import Vector
from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class Scheme(Base):
    __tablename__ = "schemes"
    __table_args__ = (CheckConstraint("level IN ('CENTRAL', 'STATE')", name="ck_schemes_level"), Index("ix_schemes_active_level", "is_active", "level"))
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(240), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text)
    ministry: Mapped[str] = mapped_column(String(240))
    level: Mapped[str] = mapped_column(String(16))
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    category_tags: Mapped[list[str]] = mapped_column(JSONB, default=list)
    benefit_type: Mapped[str] = mapped_column(String(100))
    benefit_amount_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    benefit_value_estimate: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    official_url: Mapped[str] = mapped_column(Text)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    criteria: Mapped[list["SchemeCriterion"]] = relationship(back_populates="scheme", cascade="all, delete-orphan")
    documents: Mapped[list["SchemeDocument"]] = relationship(back_populates="scheme", cascade="all, delete-orphan")
    application_steps: Mapped[list["SchemeApplicationStep"]] = relationship(back_populates="scheme", cascade="all, delete-orphan", order_by="SchemeApplicationStep.step_order")
    chunks: Mapped[list["SchemeChunk"]] = relationship(back_populates="scheme", cascade="all, delete-orphan")

class SchemeCriterion(Base):
    __tablename__ = "scheme_criteria"
    __table_args__ = (CheckConstraint("operator IN ('EQ','NEQ','GT','GTE','LT','LTE','IN','NOT_IN','BETWEEN')", name="ck_scheme_criteria_operator"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(ForeignKey("schemes.id", ondelete="CASCADE"), index=True)
    field: Mapped[str] = mapped_column(String(100))
    operator: Mapped[str] = mapped_column(String(16))
    value: Mapped[Any] = mapped_column(JSONB)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    explanation_text: Mapped[str] = mapped_column(Text)
    scheme: Mapped[Scheme] = relationship(back_populates="criteria")

class SchemeDocument(Base):
    __tablename__ = "scheme_documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(ForeignKey("schemes.id", ondelete="CASCADE"), index=True)
    document_name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    scheme: Mapped[Scheme] = relationship(back_populates="documents")

class SchemeApplicationStep(Base):
    __tablename__ = "scheme_application_steps"
    __table_args__ = (UniqueConstraint("scheme_id", "step_order", name="uq_scheme_step_order"), CheckConstraint("mode IN ('ONLINE','OFFLINE')", name="ck_application_step_mode"))
    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(ForeignKey("schemes.id", ondelete="CASCADE"), index=True)
    step_order: Mapped[int] = mapped_column(Integer)
    title: Mapped[str] = mapped_column(String(200))
    instruction: Mapped[str] = mapped_column(Text)
    mode: Mapped[str] = mapped_column(String(16))
    link: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    scheme: Mapped[Scheme] = relationship(back_populates="application_steps")

class SchemeChunk(Base):
    __tablename__ = "scheme_chunks"
    id: Mapped[int] = mapped_column(primary_key=True)
    scheme_id: Mapped[int] = mapped_column(ForeignKey("schemes.id", ondelete="CASCADE"), index=True)
    chunk_text: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(20), default="en")
    embedding: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)
    source_url: Mapped[str] = mapped_column(Text)
    scheme: Mapped[Scheme] = relationship(back_populates="chunks")

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    profile: Mapped["UserProfile | None"] = relationship(back_populates="user", cascade="all, delete-orphan", uselist=False)
    documents: Mapped[list["UserDocument"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    recommendation_history: Mapped[list["RecommendationHistory"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    chat_sessions: Mapped[list["ChatSession"]] = relationship(back_populates="user", cascade="all, delete-orphan")

class UserProfile(Base):
    __tablename__ = "user_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    gender: Mapped[str | None] = mapped_column(String(40), nullable=True)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    district: Mapped[str | None] = mapped_column(String(120), nullable=True)
    annual_income: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    occupation: Mapped[str | None] = mapped_column(String(120), nullable=True)
    social_category: Mapped[str | None] = mapped_column(String(80), nullable=True)
    education: Mapped[str | None] = mapped_column(String(120), nullable=True)
    disability_status: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    marital_status: Mapped[str | None] = mapped_column(String(40), nullable=True)
    land_ownership: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    bpl_status: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    preferred_language: Mapped[str | None] = mapped_column(String(40), nullable=True)
    user: Mapped[User] = relationship(back_populates="profile")

class UserDocument(Base):
    __tablename__ = "user_documents"
    __table_args__ = (UniqueConstraint("user_id", "document_type", name="uq_user_document_type"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    document_type: Mapped[str] = mapped_column(String(160))
    is_available: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    user: Mapped[User] = relationship(back_populates="documents")

class RecommendationHistory(Base):
    __tablename__ = "recommendation_history"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    results: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    user: Mapped[User] = relationship(back_populates="recommendation_history")

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str | None] = mapped_column(String(240), nullable=True)
    language: Mapped[str] = mapped_column(String(40), default="en")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    messages: Mapped[list["ChatMessage"]] = relationship(back_populates="session", cascade="all, delete-orphan", order_by="ChatMessage.created_at")
    user: Mapped[User] = relationship(back_populates="chat_sessions")

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("chat_sessions.id", ondelete="CASCADE"), index=True)
    role: Mapped[str] = mapped_column(String(20))
    content: Mapped[str] = mapped_column(Text)
    citations: Mapped[list[dict[str, str]]] = mapped_column(JSONB, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    session: Mapped[ChatSession] = relationship(back_populates="messages")
