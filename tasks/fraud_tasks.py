"""
tasks/fraud_tasks.py
Định nghĩa tasks cho từng agent
"""
from crewai import Task
from crewai import Agent


def create_knowledge_extraction_task(agent: Agent, data_directory: str) -> Task:
    return Task(
        description=f"""
        Thực hiện các bước sau theo thứ tự:

        **BƯỚC 1 - SCAN TÀI LIỆU:**
        Dùng directory_scanner để quét thư mục: {data_directory}
        Liệt kê tất cả files PDF, CSV, Parquet, TXT cần xử lý.

        **BƯỚC 2 - ĐỌC TỪNG FILE:**
        - Với mỗi file .txt hoặc .pdf: dùng pdf_txt_reader để đọc nội dung policy/guidelines
        - Với mỗi file .csv: dùng csv_reader để phân tích transaction data
        - Với mỗi file .parquet: dùng parquet_reader để đọc existing rules/data

        **BƯỚC 3 - PHÂN TÍCH & TỔNG HỢP:**
        Từ dữ liệu đọc được, phân tích:
        a) Policy rules & thresholds (từ PDF/TXT)
        b) Transaction fraud patterns (từ CSV): 
           - Amount patterns của fraud vs normal
           - Thời gian, địa lý, merchant category patterns
           - Velocity patterns
        c) Existing rules và performance (từ Parquet):
           - Rules nào đang hoạt động tốt (detection_rate cao, false_positive_rate thấp)
           - Gaps cần bổ sung

        **BƯỚC 4 - LƯU KNOWLEDGE BASE:**
        Dùng knowledge_store để lưu các insights theo keys:
        - "policy_rules": Toàn bộ rules từ policy documents
        - "transaction_patterns": Fraud patterns từ transaction data  
        - "existing_rules": Rules hiện có và performance metrics
        - "risk_factors": Tổng hợp các risk factors (amount, time, geo, velocity, mcc)
        - "gaps_analysis": Gaps và cơ hội cải thiện detection
        """,
        expected_output="""
        Báo cáo tóm tắt quá trình extraction gồm:
        1. Danh sách files đã xử lý
        2. Tóm tắt kiến thức từ mỗi file
        3. Key insights và patterns phát hiện được
        4. Xác nhận đã lưu vào knowledge base với các keys nào
        """,
        agent=agent,
    )


def create_fraud_rule_building_task(agent: Agent) -> Task:
    return Task(
        description="""
        Dựa trên knowledge base đã được tổng hợp, xây dựng bộ fraud detection rules hoàn chỉnh.

        **BƯỚC 1 - REVIEW KNOWLEDGE BASE:**
        Dùng knowledge_query với query="list" để xem tất cả knowledge có sẵn.
        Sau đó query từng key để hiểu đầy đủ context.

        **BƯỚC 2 - XÂY DỰNG RULES:**
        Thiết kế ít nhất 10 fraud rules mới/cải tiến, bao gồm các categories:
        
        A) Amount-based rules (dựa trên thresholds từ policy + patterns từ data)
        B) Time-based rules (giờ cao điểm fraud, velocity rules)
        C) Geographic rules (high-risk countries, location mismatch)
        D) Merchant Category rules (high-risk MCC combinations)
        E) Behavioral rules (card testing pattern, account takeover indicators)
        F) Composite rules (kết hợp nhiều factors)

        **BƯỚC 3 - FORMAT OUTPUT:**
        Mỗi rule phải có đầy đủ:
        - rule_id: Mã rule duy nhất (ví dụ: FR-001)
        - rule_name: Tên mô tả
        - category: Loại rule (amount/time/geo/mcc/behavioral/composite)
        - condition: Logic điều kiện (SQL-like hoặc pseudo-code)
        - action: BLOCK | REVIEW | FLAG | STEP_UP_AUTH
        - priority: 1 (cao nhất) đến 5 (thấp nhất)
        - risk_score_weight: Trọng số trong risk score tổng (0.0-1.0)
        - expected_detection_rate: Ước tính % fraud bắt được
        - expected_false_positive_rate: Ước tính % false alarm
        - rationale: Lý do tạo rule này (liên kết với evidence từ data/policy)
        - data_source: Nguồn dữ liệu dùng để xây rule

        **BƯỚC 4 - RISK SCORING MODEL:**
        Đề xuất risk scoring formula tổng hợp tất cả rules.
        """,
        expected_output="""
        File fraud rules hoàn chỉnh với:
        
        ## FRAUD DETECTION RULES - [Ngày tạo]
        
        ### TỔNG QUAN
        - Số rules: X
        - Phân loại: X amount, X time, X geo, X behavioral, X composite
        
        ### RULES CHI TIẾT
        [Danh sách đầy đủ tất cả rules theo format JSON-like]
        
        ### RISK SCORING MODEL
        [Formula và thresholds]
        
        ### DEPLOYMENT NOTES
        [Các lưu ý khi deploy]
        """,
        agent=agent,
        output_file="output/fraud_rules.md",
    )
