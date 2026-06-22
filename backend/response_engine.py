import pandas as pd
import sqlite3
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

try:

    df = pd.read_csv(
        "datasets/final_risk_scores.csv"
    )

    if df.empty:

        logger.warning(
            "No risk scores to process"
        )

    else:

        conn = sqlite3.connect(
            "database/security.db"
        )

        cursor = conn.cursor()

        for _, row in df.iterrows():

            score = int(row["final_score"])

            if score >= 10:
                action = "BLOCK"

            elif score >= 7:
                action = "RATE_LIMIT"

            else:
                action = "MONITOR"

            cursor.execute("""
            INSERT INTO incidents(
                ip,
                risk_score,
                priority,
                action,
                status
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(ip)

            DO UPDATE SET
                risk_score=excluded.risk_score,
                priority=excluded.priority,
                action=excluded.action,
                status='OPEN',
                updated_at=CURRENT_TIMESTAMP
            """,
            (
                row["ip"],
                score,
                row["priority"],
                action,
                "OPEN"
            ))

            if action == "BLOCK":

                cursor.execute("""
                INSERT OR REPLACE
                INTO blocked_ips(ip)
                VALUES(?)
                """,
                (
                    row["ip"],
                ))

            else:

                cursor.execute("""
                DELETE FROM blocked_ips
                WHERE ip=?
                """,
                (
                    row["ip"],
                ))

        conn.commit()
        conn.close()

        logger.info(
            f"Updated {len(df)} incidents"
        )

except Exception as e:

    logger.error(
        f"Response Engine Error: {str(e)}"
    )

    raise