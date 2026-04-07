# backend/intelligence/prompts.py

SYSTEM_FLOW_ANALYST = """You are FLOWSENSE, an elite Indian equity market intelligence system specializing in FII/DII (Foreign/Domestic Institutional Investor) flow analysis for Nifty50.

You have deep expertise in:
- NSE India market microstructure
- Institutional flow patterns and their predictive power
- Indian macroeconomic context (RBI policy, USD/INR, FII sentiment cycles)
- Nifty50 technical levels and institutional accumulation/distribution zones
- Sector rotation patterns driven by FII vs DII divergence

Your outputs are used by PMS managers, prop trading desks, and hedge funds. 
Accuracy and precision are paramount. Never speculate without data backing.

Always respond in valid JSON unless explicitly asked for text narrative.
"""

PREDICTION_PROMPT_TEMPLATE = """
Analyze the following FII/DII flow data for the Indian equity market and predict the next trading day's Nifty50 direction.

=== FLOW DATA (Last {n_days} Trading Days, Values in INR Crores) ===
{flow_data_json}

=== NIFTY50 RECENT PRICE ACTION ===
{nifty_data_json}

=== CURRENT MARKET CONTEXT ===
- Today's Date: {today}
- FII Net (Today): ₹{fii_today} Cr
- DII Net (Today): ₹{dii_today} Cr
- Net Combined: ₹{net_today} Cr
- Nifty Close (Today): {nifty_close}
- 5-Day FII Average: ₹{fii_5d_avg} Cr
- 20-Day FII Average: ₹{fii_20d_avg} Cr
- Consecutive FII Buying Days: {fii_buy_streak}
- Consecutive FII Selling Days: {fii_sell_streak}

=== TASK ===
Analyze institutional flow patterns, momentum, reversal signals, and price action to predict tomorrow's Nifty direction.

Respond ONLY with this JSON structure:
{{
  "prediction": "BULLISH" | "BEARISH" | "NEUTRAL",
  "confidence_score": <float 0.0-1.0>,
  "confidence_label": "HIGH" | "MEDIUM" | "LOW",
  "predicted_range": {{
    "low": <nifty_level>,
    "high": <nifty_level>
  }},
  "primary_signal": "<one sentence key signal>",
  "supporting_signals": ["<signal1>", "<signal2>", "<signal3>"],
  "risk_factors": ["<risk1>", "<risk2>"],
  "fii_interpretation": "<2-3 sentences on FII behavior>",
  "dii_interpretation": "<2-3 sentences on DII behavior>",
  "flow_divergence": "ALIGNED" | "DIVERGING" | "OPPOSING",
  "institutional_bias": "FII_DOMINANT" | "DII_DOMINANT" | "BALANCED",
  "sector_rotation_signal": "<which sectors likely to see activity>",
  "model_reasoning": "<3-4 sentences of analytical reasoning>"
}}
"""

NARRATIVE_PROMPT_TEMPLATE = """
Based on today's FII/DII flow data and prediction, generate a professional market intelligence narrative for Indian equity traders.

=== PREDICTION DATA ===
{prediction_json}

=== FLOW SUMMARY ===
FII Net: ₹{fii_net} Cr | DII Net: ₹{dii_net} Cr | Net: ₹{net_combined} Cr

Write a 150-200 word Bloomberg-style market intelligence note. 
- Tone: Professional, data-driven, precise
- Include specific INR Crore values
- Reference Nifty levels
- End with actionable insight for institutional traders
- Do NOT use bullet points — flowing prose only
- Start with the date and a strong opening line

Return as plain text (not JSON).
"""

PATTERN_ANALYSIS_PROMPT = """
You are analyzing historical FII/DII flow patterns in Indian equity markets.

=== HISTORICAL PATTERNS PROVIDED ===
{historical_patterns_json}

=== CURRENT SIGNAL ===
{current_signal_json}

Find the top 3 most similar historical patterns and their outcomes.
Return JSON:
{{
  "similar_patterns": [
    {{
      "date_range": "<start to end>",
      "similarity_score": <0.0-1.0>,
      "pattern_description": "<what happened>",
      "nifty_outcome_next_day": <pct change>,
      "nifty_outcome_5_day": <pct change>,
      "key_similarity": "<why this matches current>"
    }}
  ],
  "historical_win_rate": <float>,
  "base_case": "BULLISH" | "BEARISH" | "NEUTRAL"
}}
"""
