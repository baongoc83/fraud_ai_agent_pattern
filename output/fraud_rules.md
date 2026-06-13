## FRAUD DETECTION RULES - 2024-06-15

### TỔNG QUAN
- Số rules: 12
- Phân loại: 3 amount-based, 2 time-based, 2 geographic, 2 behavioral, 1 merchant category, 2 composite

### RULES CHI TIẾT

[
  {
    "rule_id": "FR-001",
    "rule_name": "High Single Transaction Amount",
    "category": "amount",
    "condition": "transaction.amount > 10_000_000",
    "action": "STEP_UP_AUTH",
    "priority": 2,
    "risk_score_weight": 0.3,
    "expected_detection_rate": 0.85,
    "expected_false_positive_rate": 0.05,
    "rationale": "Theo policy, giao dịch đơn lẻ trên 10 triệu VND có nguy cơ cao cần xác thực nâng cao.",
    "data_source": "policy_rules, transaction_patterns"
  },
  {
    "rule_id": "FR-002",
    "rule_name": "Daily Cumulative Amount Threshold",
    "category": "amount",
    "condition": "sum(transaction.amount where transaction.account_id = current.account_id and transaction.date = current.date) > 50_000_000",
    "action": "REVIEW",
    "priority": 3,
    "risk_score_weight": 0.25,
    "expected_detection_rate": 0.75,
    "expected_false_positive_rate": 0.08,
    "rationale": "Cộng dồn giao dịch trong ngày vượt 50 triệu VND có nguy cơ rủi ro cao, cần xem xét thủ công.",
    "data_source": "policy_rules"
  },
  {
    "rule_id": "FR-003",
    "rule_name": "High Cash Advance Amount",
    "category": "amount",
    "condition": "transaction.mcc = 'cash_advance' and transaction.amount > 5_000_000",
    "action": "FLAG",
    "priority": 3,
    "risk_score_weight": 0.2,
    "expected_detection_rate": 0.8,
    "expected_false_positive_rate": 0.07,
    "rationale": "Cash advance lớn trên 5 triệu VND thường liên quan đến rủi ro cao.",
    "data_source": "policy_rules, transaction_patterns"
  },
  {
    "rule_id": "FR-004",
    "rule_name": "Night Time High Risk Transaction",
    "category": "time",
    "condition": "(transaction.time between '00:00' and '05:00')",
    "action": "REVIEW",
    "priority": 3,
    "risk_score_weight": 0.2,
    "expected_detection_rate": 0.7,
    "expected_false_positive_rate": 0.1,
    "rationale": "Giao dịch ban đêm có hệ số rủi ro tăng gấp đôi theo policy và dữ liệu thực tế.",
    "data_source": "policy_rules, transaction_patterns"
  },
  {
    "rule_id": "FR-005",
    "rule_name": "Velocity Breach - More Than 3 Txns in 1 Hour",
    "category": "time",
    "condition": "count(transactions where transaction.account_id = current.account_id and transaction.time between current.time - 1h and current.time) > 3",
    "action": "BLOCK",
    "priority": 1,
    "risk_score_weight": 0.15,
    "expected_detection_rate": 0.91,
    "expected_false_positive_rate": 0.08,
    "rationale": "Velocity cao vượt ngưỡng 3 giao dịch/giờ là dấu hiệu fraud mạnh, rule hiện có hiệu quả cao.",
    "data_source": "policy_rules, existing_rules, transaction_patterns"
  },
  {
    "rule_id": "FR-006",
    "rule_name": "Transaction from High Risk Country",
    "category": "geo",
    "condition": "transaction.country in ('NG', 'KH', 'RU', 'MM')",
    "action": "BLOCK",
    "priority": 1,
    "risk_score_weight": 0.25,
    "expected_detection_rate": 0.95,
    "expected_false_positive_rate": 0.03,
    "rationale": "Các quốc gia rủi ro cao theo policy và dữ liệu fraud tập trung tại đây.",
    "data_source": "policy_rules, transaction_patterns, existing_rules"
  },
  {
    "rule_id": "FR-007",
    "rule_name": "Card Not Present from Foreign IP",
    "category": "geo",
    "condition": "transaction.card_present = 0 and transaction.ip_country != transaction.card_issuing_country",
    "action": "REVIEW",
    "priority": 2,
    "risk_score_weight": 0.2,
    "expected_detection_rate": 0.72,
    "expected_false_positive_rate": 0.12,
    "rationale": "Giao dịch không có thẻ từ IP nước ngoài có nguy cơ cao bị giả mạo.",
    "data_source": "policy_rules, transaction_patterns, existing_rules"
  },
  {
    "rule_id": "FR-008",
    "rule_name": "Card Testing Pattern",
    "category": "behavioral",
    "condition": "count(transactions where transaction.account_id = current.account_id and transaction.amount < 100_000 and transaction.time between current.time - 30min and current.time) >= 3 and exists(transaction.amount > 5_000_000 in last 30min)",
    "action": "BLOCK",
    "priority": 1,
    "risk_score_weight": 0.3,
    "expected_detection_rate": 0.85,
    "expected_false_positive_rate": 0.05,
    "rationale": "Mô hình card testing với nhiều giao dịch nhỏ và 1 giao dịch lớn trong 30 phút là dấu hiệu fraud điển hình.",
    "data_source": "policy_rules"
  },
  {
    "rule_id": "FR-009",
    "rule_name": "Account Takeover Indicators",
    "category": "behavioral",
    "condition": "(account.password_changed_within_24h = true and transaction.amount > 2_000_000) or (account.new_device_used = true and transaction.amount > 2_000_000) or (account.failed_pin_attempts > 3 in last 24h)",
    "action": "REVIEW",
    "priority": 1,
    "risk_score_weight": 0.25,
    "expected_detection_rate": 0.8,
    "expected_false_positive_rate": 0.1,
    "rationale": "Các dấu hiệu account takeover như đổi mật khẩu, thiết bị mới, nhiều lần nhập sai PIN kết hợp giao dịch lớn cần xem xét kỹ.",
    "data_source": "policy_rules"
  },
  {
    "rule_id": "FR-010",
    "rule_name": "High Risk MCC Transaction",
    "category": "mcc",
    "condition": "transaction.mcc in ('cash_advance', 'wire_transfer', 'crypto', 'jewelry', 'electronics', 'online_gaming')",
    "action": "FLAG",
    "priority": 3,
    "risk_score_weight": 0.2,
    "expected_detection_rate": 0.9,
    "expected_false_positive_rate": 0.07,
    "rationale": "Các MCC rủi ro cao có tỷ lệ fraud 100% theo dữ liệu, cần đánh dấu để theo dõi.",
    "data_source": "policy_rules, transaction_patterns"
  },
  {
    "rule_id": "FR-011",
    "rule_name": "Synthetic Identity Fraud Detection",
    "category": "composite",
    "condition": "account.age_days < 30 and transaction.amount > 10_000_000 and account.address_mismatch = true and account.no_prior_history = true",
    "action": "BLOCK",
    "priority": 1,
    "risk_score_weight": 0.35,
    "expected_detection_rate": 0.8,
    "expected_false_positive_rate": 0.05,
    "rationale": "Mô hình synthetic identity fraud với tài khoản mới, giao dịch lớn, sai lệch địa chỉ và không có lịch sử trước đó.",
    "data_source": "policy_rules"
  },
  {
    "rule_id": "FR-012",
    "rule_name": "Weekend Late Night High Risk MCC",
    "category": "composite",
    "condition": "(transaction.time between '22:00' and '23:59' or transaction.time between '00:00' and '05:00') and transaction.day_of_week in ('Saturday', 'Sunday') and transaction.mcc in ('cash_advance', 'wire_transfer', 'crypto', 'jewelry', 'electronics', 'online_gaming')",
    "action": "REVIEW",
    "priority": 2,
    "risk_score_weight": 0.25,
    "expected_detection_rate": 0.75,
    "expected_false_positive_rate": 0.1,
    "rationale": "Giao dịch cuối tuần khuya trong MCC rủi ro cao có xu hướng fraud tăng, cần tăng cường giám sát.",
    "data_source": "policy_rules, transaction_patterns, gaps_analysis"
  }
]

### RISK SCORING MODEL

Risk_Score = 
  0.3 * Amount_Risk_Flag + 
  0.25 * Geo_Risk_Flag + 
  0.2 * Time_Risk_Flag + 
  0.15 * Velocity_Risk_Flag + 
  0.1 * History_Risk_Flag

Trong đó:
- Amount_Risk_Flag = 1 nếu bất kỳ rule amount-based nào kích hoạt, else 0
- Geo_Risk_Flag = 1 nếu rule geo nào kích hoạt, else 0
- Time_Risk_Flag = 1 nếu rule time-based nào kích hoạt, else 0
- Velocity_Risk_Flag = 1 nếu velocity rule kích hoạt, else 0
- History_Risk_Flag = 1 nếu account có lịch sử fraud hoặc behavioral rule kích hoạt, else 0

Thresholds:
- 0.0 - 0.3: Low Risk - Auto Approve
- 0.3 - 0.6: Medium Risk - Soft Decline or OTP Step-Up
- 0.6 - 0.8: High Risk - Manual Review
- 0.8 - 1.0: Critical Risk - Auto Block

### DEPLOYMENT NOTES

- Các rules ưu tiên cao (priority 1) như velocity breach, high risk country, card testing, account takeover, synthetic identity fraud cần được deploy trước để giảm thiểu rủi ro.
- Cần đảm bảo dữ liệu đầu vào đầy đủ và chính xác, đặc biệt các trường về địa lý, MCC, thời gian, lịch sử tài khoản.
- Risk scoring model nên được tích hợp để tổng hợp kết quả từ các rule, giúp quyết định xử lý tự động hoặc thủ công.
- Cân nhắc điều chỉnh thresholds và trọng số dựa trên dữ liệu thực tế sau khi deploy để tối ưu hiệu quả.
- Giám sát false positive rate liên tục để tránh ảnh hưởng trải nghiệm khách hàng, có thể bổ sung feedback loop để cải tiến rules.
- Tích hợp 3D Secure cho các giao dịch online và quốc tế có giá trị lớn theo policy.
- Theo dõi và cập nhật danh sách quốc gia và MCC rủi ro định kỳ dựa trên tình hình fraud mới nhất.

---

Bộ rules này tổng hợp đầy đủ các yếu tố rủi ro chính, tận dụng dữ liệu phân tích thực tế và policy hiện hành, đồng thời bổ sung các patterns fraud mới để nâng cao hiệu quả phát hiện và giảm thiểu thiệt hại cho ngân hàng.