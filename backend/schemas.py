# backend/schemas.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime


class FlowRecord(BaseModel):
    date: str
    fii_net_value: float
    dii_net_value: float
    fii_buy_value: Optional[float] = None
    fii_sell_value: Optional[float] = None
    dii_buy_value: Optional[float] = None
    dii_sell_value: Optional[float] = None
    net_combined: Optional[float] = None


class FlowsResponse(BaseModel):
    data: List[FlowRecord]
    source: str
    count: int


class PredictionRange(BaseModel):
    low: float
    high: float


class PredictionResponse(BaseModel):
    prediction_date: Optional[str] = None
    direction: str
    confidence_score: float
    confidence_label: str
    predicted_range: Optional[PredictionRange] = None
    primary_signal: Optional[str] = None
    supporting_signals: Optional[List[str]] = None
    risk_factors: Optional[List[str]] = None
    fii_interpretation: Optional[str] = None
    dii_interpretation: Optional[str] = None
    flow_divergence: Optional[str] = None
    institutional_bias: Optional[str] = None
    sector_rotation_signal: Optional[str] = None
    model_reasoning: Optional[str] = None
    narrative: Optional[str] = None
    generated_at: Optional[str] = None
    features: Optional[dict] = None


class AccuracyResponse(BaseModel):
    total_predictions: int
    correct_predictions: int
    accuracy_pct: float
    bullish_accuracy: float
    bearish_accuracy: float
    last_10_predictions: Optional[List[dict]] = None


class SectorRecord(BaseModel):
    sector: str
    percent_change: float
    absolute_change: Optional[float] = None
    last: Optional[float] = None


class SectorsResponse(BaseModel):
    date: str
    sectors: List[SectorRecord]


class NiftyCurrentResponse(BaseModel):
    last_price: float
    day_high: float
    day_low: float
    prev_close: float
    change_pct: float


class HealthResponse(BaseModel):
    status: str
    service: str
