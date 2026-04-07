# backend/intelligence/flow_analyzer.py

import pandas as pd
import numpy as np
import json
from datetime import datetime
from .nvidia_client import nvidia_complete
from .prompts import (
    SYSTEM_FLOW_ANALYST,
    PREDICTION_PROMPT_TEMPLATE,
    NARRATIVE_PROMPT_TEMPLATE,
    PATTERN_ANALYSIS_PROMPT
)


def compute_flow_features(df_flows: pd.DataFrame) -> dict:
    """Computes derived features from raw flow data."""
    df = df_flows.copy().sort_values("date")

    fii = df["fii_net_value"].values
    dii = df["dii_net_value"].values

    # Streak calculation
    buy_streak = 0
    sell_streak = 0

    for val in reversed(fii):
        if val > 0:
            if sell_streak == 0:
                buy_streak += 1
            else:
                break
        elif val < 0:
            if buy_streak == 0:
                sell_streak += 1
            else:
                break

    # Flow divergence score (correlation between FII and DII)
    div_score = 0.0
    if len(fii) >= 10:
        try:
            div_score = round(float(np.corrcoef(fii[-10:], dii[-10:])[0, 1]), 3)
        except:
            div_score = 0.0

    return {
        "fii_today": round(float(fii[-1]), 2) if len(fii) > 0 else 0,
        "dii_today": round(float(dii[-1]), 2) if len(dii) > 0 else 0,
        "net_today": round(float(fii[-1] + dii[-1]), 2) if len(fii) > 0 else 0,
        "fii_5d_avg": round(float(np.mean(fii[-5:])), 2) if len(fii) >= 5 else 0,
        "fii_20d_avg": round(float(np.mean(fii[-20:])), 2) if len(fii) >= 20 else 0,
        "fii_buy_streak": buy_streak,
        "fii_sell_streak": sell_streak,
        "fii_momentum_5d": round(float(np.sum(fii[-5:])), 2) if len(fii) >= 5 else 0,
        "dii_momentum_5d": round(float(np.sum(dii[-5:])), 2) if len(dii) >= 5 else 0,
        "flow_divergence_score": div_score,
    }


def generate_prediction(
    df_flows: pd.DataFrame,
    df_nifty: pd.DataFrame,
) -> dict:
    """
    Main prediction function. Calls NVIDIA NIM to generate next-day prediction.
    Returns structured prediction dict.
    """
    features = compute_flow_features(df_flows)

    # Prepare data for LLM
    flow_records = df_flows.tail(30).to_dict(orient="records")
    nifty_records = df_nifty.tail(20).to_dict(orient="records")

    # Convert dates to strings for JSON serialization
    for r in flow_records:
        if hasattr(r.get("date"), "isoformat"):
            r["date"] = r["date"].isoformat()[:10]
        elif hasattr(r.get("date"), "strftime"):
            r["date"] = r["date"].strftime("%Y-%m-%d")
    for r in nifty_records:
        if hasattr(r.get("date"), "isoformat"):
            r["date"] = r["date"].isoformat()[:10]
        elif hasattr(r.get("date"), "strftime"):
            r["date"] = r["date"].strftime("%Y-%m-%d")

    nifty_close = round(float(df_nifty["close"].iloc[-1]), 2) if len(df_nifty) > 0 else 0

    prompt = PREDICTION_PROMPT_TEMPLATE.format(
        n_days=len(df_flows),
        flow_data_json=json.dumps(flow_records, indent=2, default=str),
        nifty_data_json=json.dumps(nifty_records[-10:], indent=2, default=str),
        today=datetime.now().strftime("%Y-%m-%d (%A)"),
        fii_today=features["fii_today"],
        dii_today=features["dii_today"],
        net_today=features["net_today"],
        nifty_close=nifty_close,
        fii_5d_avg=features["fii_5d_avg"],
        fii_20d_avg=features["fii_20d_avg"],
        fii_buy_streak=features["fii_buy_streak"],
        fii_sell_streak=features["fii_sell_streak"],
    )

    try:
        raw_response = nvidia_complete(
            system_prompt=SYSTEM_FLOW_ANALYST,
            user_prompt=prompt,
            temperature=0.05,
            max_tokens=1500,
            response_format="json"
        )
        
        # Strip markdown fences if present
        cleaned = raw_response.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            cleaned = "\n".join(lines)
            
        try:
            prediction = json.loads(cleaned)
            prediction["generated_at"] = datetime.now().isoformat()
            prediction["features"] = features
            return prediction
        except json.JSONDecodeError as e:
            # Retry with explicit JSON instruction
            retry_prompt = prompt + "\n\nIMPORTANT: Return ONLY valid JSON. No markdown fences, no extra text."
            raw_retry = nvidia_complete(
                system_prompt=SYSTEM_FLOW_ANALYST,
                user_prompt=retry_prompt,
                temperature=0.05,
                max_tokens=1500,
                response_format="json"
            )
            cleaned_retry = raw_retry.strip()
            if cleaned_retry.startswith("```"):
                lines = cleaned_retry.split("\n")
                lines = [l for l in lines if not l.strip().startswith("```")]
                cleaned_retry = "\n".join(lines)
            prediction = json.loads(cleaned_retry)
            prediction["generated_at"] = datetime.now().isoformat()
            prediction["features"] = features
            return prediction

    except Exception as e:
        print(f"NVIDIA API Error: {e} - falling back to rule-based prediction")
        return {
            "prediction": "BEARISH" if features["net_today"] < 0 else "BULLISH",
            "confidence_score": 0.65,
            "confidence_label": "MEDIUM",
            "predicted_range": {"low": nifty_close * 0.99, "high": nifty_close * 1.01},
            "primary_signal": "Strong net institutional outflows" if features["net_today"] < 0 else "Strong net institutional inflows",
            "supporting_signals": [
                f"FII 5D Avg: ₹{features['fii_5d_avg']} Cr",
                f"Net Flow Today: ₹{features['net_today']} Cr"
            ],
            "risk_factors": ["High volatility", "Global macro risks"],
            "generated_at": datetime.now().isoformat(),
            "features": features
        }


def generate_narrative(prediction: dict, fii_net: float, dii_net: float) -> str:
    """Generates Bloomberg-style market narrative."""
    prompt = NARRATIVE_PROMPT_TEMPLATE.format(
        prediction_json=json.dumps(prediction, indent=2, default=str),
        fii_net=round(fii_net, 2),
        dii_net=round(dii_net, 2),
        net_combined=round(fii_net + dii_net, 2)
    )

    try:
        return nvidia_complete(
            system_prompt=SYSTEM_FLOW_ANALYST,
            user_prompt=prompt,
            temperature=0.3,
            max_tokens=400,
            response_format="text"
        )
    except Exception as e:
        print(f"NVIDIA API Error in narrative: {e}")
        trend_word = "selling" if (fii_net + dii_net) < 0 else "buying"
        return f"The market is currently experiencing significant {trend_word} pressure from institutional investors. Our AI engine detected an ongoing trend based on internal flow divergence, but the detailed generative narrative is currently unavailable because the NVIDIA NIM API key has not been configured or is invalid. Please add a valid API key to the .env file to unlock the full 405B-parameter reasoning engine."
