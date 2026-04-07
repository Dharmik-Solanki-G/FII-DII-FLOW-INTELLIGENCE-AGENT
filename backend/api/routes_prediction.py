# backend/api/routes_prediction.py

from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Prediction
import json
from datetime import date, timedelta
import asyncio

router = APIRouter(tags=["Predictions"])


@router.get("/prediction/latest")
def get_latest_prediction():
    """Returns the most recent prediction."""
    db: Session = SessionLocal()
    try:
        pred = (
            db.query(Prediction)
            .order_by(Prediction.generated_at.desc())
            .first()
        )

        if not pred:
            return {
                "direction": "NEUTRAL",
                "confidence_score": 0.5,
                "confidence_label": "LOW",
                "predicted_range": {"low": 0, "high": 0},
                "primary_signal": "No prediction generated yet. Run /prediction/generate first.",
                "supporting_signals": [],
                "risk_factors": [],
                "model_reasoning": "Awaiting first prediction generation.",
                "narrative": "No market narrative available yet.",
                "generated_at": None,
                "features": {}
            }

        # Parse full_json
        full_data = {}
        if pred.full_json:
            try:
                full_data = json.loads(pred.full_json)
            except:
                pass

        return {
            "prediction_date": str(pred.prediction_date),
            "direction": pred.direction,
            "confidence_score": pred.confidence_score,
            "confidence_label": pred.confidence_label,
            "predicted_range": {
                "low": pred.predicted_range_low or 0,
                "high": pred.predicted_range_high or 0
            },
            "primary_signal": pred.primary_signal,
            "supporting_signals": full_data.get("supporting_signals", []),
            "risk_factors": full_data.get("risk_factors", []),
            "fii_interpretation": full_data.get("fii_interpretation", ""),
            "dii_interpretation": full_data.get("dii_interpretation", ""),
            "flow_divergence": full_data.get("flow_divergence", ""),
            "institutional_bias": full_data.get("institutional_bias", ""),
            "sector_rotation_signal": full_data.get("sector_rotation_signal", ""),
            "model_reasoning": pred.model_reasoning,
            "narrative": full_data.get("narrative", ""),
            "generated_at": str(pred.generated_at) if pred.generated_at else None,
            "features": full_data.get("features", {}),
        }
    finally:
        db.close()


@router.get("/prediction/history")
def get_prediction_history(limit: int = 10):
    """Returns prediction history."""
    db: Session = SessionLocal()
    try:
        preds = (
            db.query(Prediction)
            .order_by(Prediction.prediction_date.desc())
            .limit(limit)
            .all()
        )

        data = []
        for p in preds:
            data.append({
                "prediction_date": str(p.prediction_date),
                "direction": p.direction,
                "confidence_score": p.confidence_score,
                "actual_direction": p.actual_direction,
                "was_correct": p.was_correct,
                "generated_at": str(p.generated_at) if p.generated_at else None,
            })

        return {"predictions": data, "count": len(data)}
    finally:
        db.close()


@router.post("/prediction/generate")
async def trigger_prediction():
    """Manual trigger for EOD prediction generation."""
    from scheduler.jobs import eod_prediction_job
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, eod_prediction_job)
    return {"status": "prediction_generation_triggered"}
