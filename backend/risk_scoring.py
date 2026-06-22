import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    df = pd.read_csv(
        "datasets/security_alerts.csv"
    )

    if df.empty:
        logger.warning("No security alerts to score")
        risk = pd.DataFrame(columns=["ip", "risk_score"])
    else:
        scores = {}

        for _, row in df.iterrows():

            ip = row["ip"]

            threat = row["threat"]

            if ip not in scores:
                scores[ip] = 0

            if threat == "Recon Activity":
                scores[ip] += 2

            elif threat == "Brute Force":
                scores[ip] += 3

            elif threat == "SQL Injection":
                scores[ip] += 5

            elif threat == "Directory Traversal":
                scores[ip] += 5

        risk = pd.DataFrame(
            list(scores.items()),
            columns=[
                "ip",
                "risk_score"
            ]
        )

        logger.info(f"Risk scores computed for {len(risk)} IPs")

    risk.to_csv(
        "datasets/risk_scores.csv",
        index=False
    )

    print(risk.head())

except Exception as e:
    logger.error(f"Error computing risk scores: {str(e)}")
    # Create empty CSV to prevent downstream errors
    pd.DataFrame(columns=["ip", "risk_score"]).to_csv("datasets/risk_scores.csv", index=False)
    raise