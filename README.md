# 🛡️ Fraud Rules Generation Crew

Multi-Agent system dùng **CrewAI** để tự động đọc tài liệu (PDF, CSV, Parquet), tổng hợp kiến thức về fraud, và xây dựng bộ fraud detection rules có thể deploy.

---

## 🏗️ Kiến trúc

```
┌─────────────────────────────────────────────────────────┐
│                    FRAUD RULES CREW                      │
│                                                          │
│  ┌──────────────────────┐    ┌──────────────────────┐   │
│  │  Agent 1             │    │  Agent 2             │   │
│  │  Knowledge Extractor │───▶│  Fraud Rule Builder  │   │
│  │                      │    │                      │   │
│  │  Tools:              │    │  Tools:              │   │
│  │  - directory_scanner │    │  - knowledge_query   │   │
│  │  - pdf_txt_reader    │    │                      │   │
│  │  - csv_reader        │    │  Output:             │   │
│  │  - parquet_reader    │    │  fraud_rules.md      │   │
│  │  - knowledge_store   │    │                      │   │
│  └──────────────────────┘    └──────────────────────┘   │
│           │                           ▲                  │
│           └──── Knowledge Base ───────┘                  │
│                 (in-memory dict)                         │
└─────────────────────────────────────────────────────────┘
         ▲
         │
┌────────┴──────────┐
│   sample_data/    │
│   ├── fraud_policy.txt    (Policy & Guidelines)
│   ├── transactions.csv    (Historical fraud data)
│   └── existing_rules.parquet (Current rules + metrics)
└───────────────────┘
```

---

## 📁 Cấu trúc Project

```
fraud_rules_crew/
├── main.py                    # Entry point
├── requirements.txt
├── .env.example               # Template API keys
├── create_sample_parquet.py   # Tạo sample data
│
├── agents/
│   └── fraud_agents.py        # Agent 1 & Agent 2 definitions
│
├── tasks/
│   └── fraud_tasks.py         # Task definitions cho mỗi agent
│
├── tools/
│   └── document_tools.py      # Custom tools: đọc PDF/CSV/Parquet
│
├── sample_data/               # Data mẫu để test
│   ├── fraud_policy.txt
│   ├── transactions.csv
│   └── existing_rules.parquet
│
└── output/
    └── fraud_rules.md         # Generated fraud rules (auto-created)
```

---

## 🚀 Cài đặt và Chạy

### 1. Clone & Setup

```bash
git clone <repo>
cd fraud_rules_crew

# Tạo virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# Cài dependencies
pip install -r requirements.txt
```

### 2. Cấu hình API Key

```bash
cp .env.example .env
```

Mở `.env` và điền API key:

```env
# Chọn 1 trong 2:
OPENAI_API_KEY=sk-...          # GPT-4o
ANTHROPIC_API_KEY=sk-ant-...   # Claude Sonnet
```

### 3. Tạo sample Parquet data (lần đầu)

```bash
python create_sample_parquet.py
```

### 4. Chạy

```bash
# Dùng OpenAI GPT-4o (default)
python main.py

# Dùng Anthropic Claude
python main.py --llm claude

# Chỉ định thư mục data của bạn
python main.py --data-dir /path/to/your/documents --llm claude
```

---

## 🤖 Chi tiết Agents

### Agent 1: Knowledge Extractor

| Thuộc tính | Giá trị |
|-----------|---------|
| Role | Document Knowledge Extractor |
| Tools | directory_scanner, pdf_txt_reader, csv_reader, parquet_reader, knowledge_store |
| Output | Knowledge base (in-memory) với 5 keys |

**Workflow:**
1. Scan thư mục → liệt kê tất cả files
2. Đọc từng file theo loại
3. Phân tích fraud patterns từ data
4. Lưu vào knowledge base với keys: `policy_rules`, `transaction_patterns`, `existing_rules`, `risk_factors`, `gaps_analysis`

### Agent 2: Fraud Rule Builder

| Thuộc tính | Giá trị |
|-----------|---------|
| Role | Fraud Rule Engineer |
| Tools | knowledge_query |
| Output | `output/fraud_rules.md` |

**Workflow:**
1. Query knowledge base để lấy toàn bộ context
2. Phân tích gaps trong existing rules
3. Xây dựng ≥10 rules mới với đầy đủ metadata
4. Đề xuất risk scoring model tổng hợp

---

## 📊 Tools

| Tool | Mô tả | Input |
|------|-------|-------|
| `directory_scanner` | Quét thư mục, liệt kê files | `directory_path`, `file_types` |
| `pdf_txt_reader` | Đọc PDF/TXT text content | `file_path` |
| `csv_reader` | Phân tích CSV + fraud stats | `file_path` |
| `parquet_reader` | Đọc Parquet files | `file_path` |
| `knowledge_store` | Lưu knowledge vào store | `key`, `content` |
| `knowledge_query` | Query knowledge store | `query` |

---

## 📄 Output Format

File `output/fraud_rules.md` chứa:

```markdown
## FRAUD DETECTION RULES

### Rule FR-001: High Amount Night Transaction
- **Category**: composite
- **Condition**: amount > 10000000 AND hour BETWEEN 0 AND 5 AND card_present = 0
- **Action**: BLOCK
- **Priority**: 1
- **Expected Detection Rate**: 87%
- **Expected False Positive Rate**: 5%
- **Rationale**: Từ transaction data: 73% fraud xảy ra 0h-5h...
- **Data Source**: transactions.csv + fraud_policy.txt
```

---

## 🔧 Mở rộng

### Thêm loại file mới

```python
# tools/document_tools.py
class ExcelReaderTool(BaseTool):
    name: str = "excel_reader"
    # ...

# agents/fraud_agents.py  
tools=[..., ExcelReaderTool()]
```

### Dùng Vector Store thay vì in-memory

```python
# Thay KnowledgeStoreTool bằng ChromaDB/Qdrant
import chromadb

class ChromaKnowledgeStoreTool(BaseTool):
    def _run(self, key: str, content: str) -> str:
        client = chromadb.Client()
        collection = client.get_or_create_collection("fraud_knowledge")
        collection.add(documents=[content], ids=[key])
        return f"Stored in ChromaDB: {key}"
```

### Thêm PySpark cho dữ liệu lớn

```python
# tools/document_tools.py
class SparkParquetReaderTool(BaseTool):
    def _run(self, file_path: str) -> str:
        from pyspark.sql import SparkSession
        spark = SparkSession.builder.appName("FraudAgents").getOrCreate()
        df = spark.read.parquet(file_path)
        # Convert sample to pandas cho LLM
        sample = df.limit(1000).toPandas()
        return sample.describe().to_json()
```

---

## ⚙️ Requirements

- Python 3.10+
- API key: OpenAI GPT-4o hoặc Anthropic Claude Sonnet
- RAM: ~2GB (cho embedding nếu dùng ChromaDB)
