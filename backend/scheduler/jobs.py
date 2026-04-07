# backend/scheduler/jobs.py

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

IST = pytz.timezone("Asia/Kolkata")


def refresh_fii_dii_job():
    """Runs every 15 min during market hours to refresh NSE data."""
    from scrapers.nse_scraper import fetch_fii_dii_data
    from models import FiiDiiDaily
    from database import SessionLocal

    try:
        df = fetch_fii_dii_data(days=5)  # Only last 5 days for efficiency
        db = SessionLocal()
        for _, row in df.iterrows():
            dt = row["date"].date() if hasattr(row["date"], "date") else row["date"]
            existing = db.query(FiiDiiDaily).filter(
                FiiDiiDaily.date == dt
            ).first()
            if not existing:
                db.add(FiiDiiDaily(
                    date=dt,
                    fii_net_value=row["fii_net_value"],
                    dii_net_value=row["dii_net_value"],
                    fii_buy_value=row["fii_buy_value"],
                    fii_sell_value=row["fii_sell_value"],
                    dii_buy_value=row["dii_buy_value"],
                    dii_sell_value=row["dii_sell_value"],
                    net_combined=row["net_combined"]
                ))
        db.commit()
        db.close()
        print("[SCHEDULER] FII/DII data refreshed")
    except Exception as e:
        print(f"[SCHEDULER ERROR] {e}")


def eod_prediction_job():
    """
    Runs at 3:45 PM IST (after NSE close) to generate next-day prediction.
    """
    from scrapers.nse_scraper import fetch_fii_dii_data
    from scrapers.nifty_price import fetch_nifty_ohlcv
    from intelligence.flow_analyzer import generate_prediction, generate_narrative
    from models import Prediction, FiiDiiDaily, NiftyOHLCV
    from database import SessionLocal
    import json
    import pandas as pd
    from datetime import date, timedelta

    try:
        # Try live data first, fall back to DB
        try:
            df_flows = fetch_fii_dii_data(days=30)
        except Exception:
            db = SessionLocal()
            records = db.query(FiiDiiDaily).order_by(FiiDiiDaily.date.desc()).limit(30).all()
            db.close()
            if records:
                df_flows = pd.DataFrame([{
                    "date": r.date, "fii_net_value": r.fii_net_value,
                    "dii_net_value": r.dii_net_value, "fii_buy_value": r.fii_buy_value,
                    "fii_sell_value": r.fii_sell_value, "dii_buy_value": r.dii_buy_value,
                    "dii_sell_value": r.dii_sell_value, "net_combined": r.net_combined,
                } for r in reversed(records)])
                df_flows["date"] = pd.to_datetime(df_flows["date"])
            else:
                print("[SCHEDULER EOD] No flow data available")
                return

        try:
            df_nifty = fetch_nifty_ohlcv(days=30)
        except Exception:
            db = SessionLocal()
            records = db.query(NiftyOHLCV).order_by(NiftyOHLCV.date.desc()).limit(30).all()
            db.close()
            if records:
                df_nifty = pd.DataFrame([{
                    "date": r.date, "open": r.open, "high": r.high,
                    "low": r.low, "close": r.close, "volume": r.volume,
                } for r in reversed(records)])
                df_nifty["date"] = pd.to_datetime(df_nifty["date"])
            else:
                print("[SCHEDULER EOD] No nifty data available")
                return

        if df_flows.empty or df_nifty.empty:
            print("[SCHEDULER EOD] Empty DataFrames — skipping prediction")
            return

        prediction = generate_prediction(df_flows, df_nifty)

        try:
            narrative = generate_narrative(
                prediction,
                fii_net=float(df_flows["fii_net_value"].iloc[-1]),
                dii_net=float(df_flows["dii_net_value"].iloc[-1])
            )
            prediction["narrative"] = narrative
        except Exception as e:
            prediction["narrative"] = f"Narrative generation failed: {e}"
            print(f"[SCHEDULER] Narrative generation failed: {e}")

        tomorrow = date.today() + timedelta(days=1)
        # Skip weekends
        if tomorrow.weekday() == 5:
            tomorrow = tomorrow + timedelta(days=2)
        elif tomorrow.weekday() == 6:
            tomorrow = tomorrow + timedelta(days=1)

        db = SessionLocal()
        # Remove old prediction for tomorrow if exists
        db.query(Prediction).filter(Prediction.prediction_date == tomorrow).delete()

        pred_record = Prediction(
            prediction_date=tomorrow,
            direction=prediction.get("prediction"),
            confidence_score=prediction.get("confidence_score"),
            confidence_label=prediction.get("confidence_label"),
            predicted_range_low=prediction.get("predicted_range", {}).get("low"),
            predicted_range_high=prediction.get("predicted_range", {}).get("high"),
            primary_signal=prediction.get("primary_signal"),
            model_reasoning=prediction.get("model_reasoning"),
            full_json=json.dumps(prediction, default=str)
        )
        db.add(pred_record)
        db.commit()
        db.close()
        print(f"[SCHEDULER] EOD prediction generated: {prediction.get('prediction')} @ {prediction.get('confidence_score')}")
    except Exception as e:
        print(f"[SCHEDULER EOD ERROR] {e}")
        import traceback
        traceback.print_exc()


def accuracy_update_job():
    """
    Runs at 9:30 AM IST to mark yesterday's prediction as correct/incorrect.
    """
    from models import Prediction, NiftyOHLCV, AccuracyLog
    from database import SessionLocal
    from datetime import date, timedelta

    try:
        db = SessionLocal()
        today = date.today()

        # Find prediction for today (made yesterday)
        pred = db.query(Prediction).filter(
            Prediction.prediction_date == today,
            Prediction.actual_direction.is_(None)
        ).first()

        if not pred:
            db.close()
            return

        # Get today's actual close vs yesterday's close
        today_nifty = db.query(NiftyOHLCV).filter(NiftyOHLCV.date == today).first()
        yesterday_nifty = db.query(NiftyOHLCV).filter(
            NiftyOHLCV.date == today - timedelta(days=1)
        ).first()

        if not today_nifty or not yesterday_nifty:
            db.close()
            return

        pct_change = (today_nifty.close - yesterday_nifty.close) / yesterday_nifty.close * 100
        actual = "BULLISH" if pct_change > 0.1 else ("BEARISH" if pct_change < -0.1 else "NEUTRAL")

        pred.actual_direction = actual
        pred.actual_close = today_nifty.close
        pred.was_correct = (pred.direction == actual)

        # Update accuracy log
        total = db.query(Prediction).filter(Prediction.was_correct.isnot(None)).count()
        correct = db.query(Prediction).filter(Prediction.was_correct == True).count()

        acc_log = db.query(AccuracyLog).first()
        if not acc_log:
            acc_log = AccuracyLog()
            db.add(acc_log)

        acc_log.total_predictions = total
        acc_log.correct_predictions = correct
        acc_log.accuracy_pct = round(correct / total * 100, 2) if total > 0 else 0

        db.commit()
        db.close()
        print(f"[SCHEDULER] Accuracy updated: {correct}/{total} = {acc_log.accuracy_pct}%")
    except Exception as e:
        print(f"[SCHEDULER ACCURACY ERROR] {e}")


def start_scheduler():
    scheduler = BackgroundScheduler(timezone=IST)

    # Every 15 min on weekdays during market hours (9:00 AM - 4:00 PM IST)
    scheduler.add_job(
        refresh_fii_dii_job,
        CronTrigger(day_of_week="mon-fri", hour="9-15", minute="0,15,30,45", timezone=IST)
    )

    # EOD prediction at 3:45 PM IST on weekdays
    scheduler.add_job(
        eod_prediction_job,
        CronTrigger(day_of_week="mon-fri", hour=15, minute=45, timezone=IST)
    )

    # Accuracy update at 9:30 AM IST on weekdays
    scheduler.add_job(
        accuracy_update_job,
        CronTrigger(day_of_week="mon-fri", hour=9, minute=30, timezone=IST)
    )

    scheduler.start()
    print("[SCHEDULER] Started — IST timezone")
    return scheduler
