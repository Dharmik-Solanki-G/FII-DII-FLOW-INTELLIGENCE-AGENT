# backend/api/routes_accuracy.py

from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Prediction, AccuracyLog

router = APIRouter(tags=["Accuracy"])


@router.get("/accuracy")
def get_accuracy():
    """Returns prediction accuracy statistics."""
    db: Session = SessionLocal()
    try:
        acc = db.query(AccuracyLog).first()

        # Calculate from predictions table if no log
        total = db.query(Prediction).filter(Prediction.was_correct.isnot(None)).count()
        correct = db.query(Prediction).filter(Prediction.was_correct == True).count()

        # Bullish accuracy
        bullish_total = db.query(Prediction).filter(
            Prediction.direction == "BULLISH",
            Prediction.was_correct.isnot(None)
        ).count()
        bullish_correct = db.query(Prediction).filter(
            Prediction.direction == "BULLISH",
            Prediction.was_correct == True
        ).count()

        # Bearish accuracy
        bearish_total = db.query(Prediction).filter(
            Prediction.direction == "BEARISH",
            Prediction.was_correct.isnot(None)
        ).count()
        bearish_correct = db.query(Prediction).filter(
            Prediction.direction == "BEARISH",
            Prediction.was_correct == True
        ).count()

        # Last 10 predictions
        last_10 = (
            db.query(Prediction)
            .order_by(Prediction.prediction_date.desc())
            .limit(10)
            .all()
        )

        last_10_data = [
            {
                "date": str(p.prediction_date),
                "direction": p.direction,
                "confidence": p.confidence_score,
                "actual": p.actual_direction,
                "correct": p.was_correct
            }
            for p in last_10
        ]

        return {
            "total_predictions": total if total > 0 else (acc.total_predictions if acc else 0),
            "correct_predictions": correct if total > 0 else (acc.correct_predictions if acc else 0),
            "accuracy_pct": round(correct / total * 100, 2) if total > 0 else (acc.accuracy_pct if acc else 0),
            "bullish_accuracy": round(bullish_correct / bullish_total * 100, 2) if bullish_total > 0 else (acc.bullish_accuracy if acc else 0),
            "bearish_accuracy": round(bearish_correct / bearish_total * 100, 2) if bearish_total > 0 else (acc.bearish_accuracy if acc else 0),
            "last_10_predictions": last_10_data
        }
    finally:
        db.close()
