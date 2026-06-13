"""Script tạo sample parquet file cho demo"""
import pandas as pd
import os

data = {
    "rule_id": ["R001", "R002", "R003", "R004", "R005"],
    "rule_name": [
        "High Amount Night Transaction",
        "Foreign Card Not Present",
        "Velocity Breach",
        "High Risk Country",
        "New Account Large Txn"
    ],
    "condition": [
        "amount > 10000000 AND hour BETWEEN 0 AND 5",
        "card_present = 0 AND country != 'VN'",
        "txn_count_1h > 5",
        "country IN ('NG', 'RU', 'KH', 'MM')",
        "account_age_days < 30 AND amount > 2000000"
    ],
    "action": ["BLOCK", "REVIEW", "BLOCK", "BLOCK", "REVIEW"],
    "priority": [1, 2, 1, 1, 2],
    "false_positive_rate": [0.05, 0.12, 0.08, 0.03, 0.15],
    "detection_rate": [0.87, 0.72, 0.91, 0.95, 0.68]
}

df = pd.DataFrame(data)
output_path = os.path.join(os.path.dirname(__file__), "sample_data", "existing_rules.parquet")
df.to_parquet(output_path, index=False)
print(f"Created: {output_path}")
print(df.to_string())
