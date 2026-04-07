# backend/models.py
from sqlalchemy import Column, Integer, Float, String, DateTime, Date, Boolean, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class FiiDiiDaily(Base):
    __tablename__ = "fii_dii_daily"
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, unique=True, nullable=False, index=True)
    fii_net_value = Column(Float, nullable=False)
    dii_net_value = Column(Float, nullable=False)
    fii_buy_value = Column(Float)
    fii_sell_value = Column(Float)
    dii_buy_value = Column(Float)
    dii_sell_value = Column(Float)
    net_combined = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class NiftyOHLCV(Base):
    __tablename__ = "nifty_ohlcv"
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, unique=True, nullable=False, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    prediction_date = Column(Date, nullable=False, index=True)  # date prediction is FOR
    generated_at = Column(DateTime, default=datetime.utcnow)
    direction = Column(String(10))  # BULLISH / BEARISH / NEUTRAL
    confidence_score = Column(Float)
    confidence_label = Column(String(10))
    predicted_range_low = Column(Float)
    predicted_range_high = Column(Float)
    primary_signal = Column(Text)
    model_reasoning = Column(Text)
    full_json = Column(Text)  # Full prediction JSON blob
    # Accuracy tracking (filled next day)
    actual_direction = Column(String(10), nullable=True)
    actual_close = Column(Float, nullable=True)
    was_correct = Column(Boolean, nullable=True)


class SectorFlow(Base):
    __tablename__ = "sector_flows"
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False, index=True)
    sector = Column(String(50))
    percent_change = Column(Float)
    absolute_change = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class AccuracyLog(Base):
    __tablename__ = "accuracy_log"
    id = Column(Integer, primary_key=True, autoincrement=True)
    total_predictions = Column(Integer, default=0)
    correct_predictions = Column(Integer, default=0)
    accuracy_pct = Column(Float, default=0.0)
    bullish_accuracy = Column(Float, default=0.0)
    bearish_accuracy = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.utcnow)
