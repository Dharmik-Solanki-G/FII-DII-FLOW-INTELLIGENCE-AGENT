# scripts/backtest.py
# Backtest prediction accuracy against historical data

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))

from database import SessionLocal
from models import Prediction, NiftyOHLCV


def run_backtest():
    """Backtest all predictions that have actual outcomes."""
    db = SessionLocal()

    preds = db.query(Prediction).filter(
        Prediction.was_correct.isnot(None)
    ).order_by(Prediction.prediction_date).all()

    if not preds:
        print("No predictions with outcomes to backtest.")
        db.close()
        return

    total = len(preds)
    correct = sum(1 for p in preds if p.was_correct)
    bullish = [p for p in preds if p.direction == "BULLISH"]
    bearish = [p for p in preds if p.direction == "BEARISH"]
    bull_correct = sum(1 for p in bullish if p.was_correct)
    bear_correct = sum(1 for p in bearish if p.was_correct)

    print(f"{'=' * 50}")
    print(f"FLOWSENSE-IN Backtest Results")
    print(f"{'=' * 50}")
    print(f"Total Predictions:    {total}")
    print(f"Correct:              {correct}")
    print(f"Accuracy:             {correct/total*100:.1f}%")
    print(f"Bullish ({len(bullish)} total):  {bull_correct}/{len(bullish)} = {bull_correct/max(len(bullish),1)*100:.1f}%")
    print(f"Bearish ({len(bearish)} total):  {bear_correct}/{len(bearish)} = {bear_correct/max(len(bearish),1)*100:.1f}%")
    print(f"{'=' * 50}")

    db.close()


if __name__ == "__main__":
    run_backtest()
