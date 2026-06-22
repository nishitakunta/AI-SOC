import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    df = pd.read_csv(
        "datasets/parsed_logs.csv"
    )

    if df.empty:
        logger.warning("No parsed logs to create alerts")
        df["threat"] = []
        df.to_csv("datasets/security_alerts.csv", index=False)
        print("No alerts generated")
    else:
        threats = []

        for _, row in df.iterrows():

            url = str(row["url"]).lower()

            threat = "Normal"

            if "wp-admin" in url or "administrator" in url:
                threat = "Recon Activity"

            elif row["status"] == 401:
                threat = "Brute Force"

            elif "or 1=1" in url:
                threat = "SQL Injection"

            elif "../" in url:
                threat = "Directory Traversal"

            threats.append(threat)

        df["threat"] = threats

        df.to_csv(
            "datasets/security_alerts.csv",
            index=False
        )

        logger.info("Alerts created successfully")
        print(
            df["threat"].value_counts()
        )

except Exception as e:
    logger.error(f"Error creating alerts: {str(e)}")
    # Create empty CSV to prevent downstream errors
    pd.DataFrame(columns=["threat"]).to_csv("datasets/security_alerts.csv", index=False)
    raise