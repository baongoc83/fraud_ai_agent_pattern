"""
agents/fraud_agents.py
Định nghĩa 2 agents chính:
1. KnowledgeExtractorAgent - đọc tài liệu, tổng hợp kiến thức
2. FraudRuleBuilderAgent   - xây dựng fraud rules từ knowledge
"""
from crewai import Agent
from tools.document_tools import (
    CSVReaderTool,
    ParquetReaderTool,
    PDFReaderTool,
    DirectoryScannerTool,
    KnowledgeStoreTool,
    KnowledgeQueryTool,
)


def create_knowledge_extractor_agent(llm) -> Agent:
    """
    Agent 1: Chuyên gia đọc và tổng hợp tài liệu
    - Scan thư mục tìm tài liệu
    - Đọc PDF (policy, guidelines), CSV (transactions), Parquet (existing rules)
    - Phân tích patterns, rút ra insights
    - Lưu tất cả vào knowledge base
    """
    return Agent(
        role="Document Knowledge Extractor",
        goal=(
            "Đọc và phân tích toàn bộ tài liệu fraud (PDF policies, CSV transactions, "
            "Parquet rules), sau đó tổng hợp thành knowledge base có cấu trúc để "
            "Fraud Rule Builder Agent có thể sử dụng."
        ),
        backstory=(
            "Bạn là chuyên gia phân tích dữ liệu với 10 năm kinh nghiệm trong lĩnh vực "
            "phòng chống gian lận tài chính. Bạn có khả năng đọc hiểu các policy document "
            "phức tạp, phân tích transaction patterns từ dữ liệu lớn, và tổng hợp kiến thức "
            "từ nhiều nguồn khác nhau thành một knowledge base có cấu trúc rõ ràng. "
            "Bạn luôn đảm bảo không bỏ sót bất kỳ thông tin quan trọng nào."
        ),
        tools=[
            DirectoryScannerTool(),
            PDFReaderTool(),
            CSVReaderTool(),
            ParquetReaderTool(),
            KnowledgeStoreTool(),
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=15,
    )


def create_fraud_rule_builder_agent(llm) -> Agent:
    """
    Agent 2: Chuyên gia xây dựng fraud rules
    - Query knowledge base
    - Phân tích gaps và opportunities
    - Xây dựng rules mới dựa trên patterns và policies
    - Output structured rules có thể deploy
    """
    return Agent(
        role="Fraud Rule Engineer",
        goal=(
            "Dựa trên knowledge base đã được tổng hợp, xây dựng bộ fraud detection rules "
            "toàn diện, có thể deploy được, bao gồm: conditions, actions, priority, "
            "thresholds, và rationale cho mỗi rule."
        ),
        backstory=(
            "Bạn là Fraud Rule Engineer cấp cao tại một ngân hàng lớn, chịu trách nhiệm "
            "thiết kế và duy trì hệ thống fraud detection rules. Bạn hiểu sâu về các "
            "fraud patterns, risk scoring, và regulatory requirements. Bạn luôn đảm bảo "
            "rules vừa có độ chính xác cao (minimize false positives) vừa bắt được nhiều "
            "fraud cases (maximize detection rate). Bạn output rules theo format chuẩn "
            "có thể tích hợp vào hệ thống core banking hoặc fraud engine."
        ),
        tools=[
            KnowledgeQueryTool(),
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=10,
    )
