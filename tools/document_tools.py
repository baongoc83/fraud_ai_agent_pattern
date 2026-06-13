"""
tools/document_tools.py
Custom CrewAI tools để đọc PDF, CSV, Parquet
"""
import os
import json
import pandas as pd
from typing import Type, Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


# ─── Input Schemas ───────────────────────────────────────────────────────────

class FilePathInput(BaseModel):
    file_path: str = Field(description="Đường dẫn tuyệt đối hoặc tương đối đến file")


class DirectoryInput(BaseModel):
    directory_path: str = Field(description="Đường dẫn đến thư mục chứa tài liệu")
    file_types: Optional[str] = Field(
        default="pdf,csv,parquet,txt",
        description="Các loại file cần đọc, phân cách bằng dấu phẩy"
    )


class QueryInput(BaseModel):
    query: str = Field(description="Câu hỏi hoặc từ khóa cần tìm trong knowledge base")


# ─── Tool 1: Đọc CSV ─────────────────────────────────────────────────────────

class CSVReaderTool(BaseTool):
    name: str = "csv_reader"
    description: str = (
        "Đọc file CSV và trả về thống kê, schema, và sample data. "
        "Dùng để phân tích transaction data, fraud labels, risk scores."
    )
    args_schema: Type[BaseModel] = FilePathInput

    def _run(self, file_path: str) -> str:
        try:
            df = pd.read_csv(file_path)
            
            result = {
                "file": os.path.basename(file_path),
                "shape": {"rows": len(df), "columns": len(df.columns)},
                "columns": list(df.columns),
                "dtypes": df.dtypes.astype(str).to_dict(),
                "sample_rows": df.head(5).to_dict(orient="records"),
                "statistics": {}
            }
            
            # Thống kê numeric columns
            numeric_cols = df.select_dtypes(include="number").columns.tolist()
            for col in numeric_cols:
                result["statistics"][col] = {
                    "min": float(df[col].min()),
                    "max": float(df[col].max()),
                    "mean": round(float(df[col].mean()), 4),
                    "null_count": int(df[col].isnull().sum())
                }
            
            # Fraud label phân tích nếu có
            if "is_fraud" in df.columns:
                fraud_count = int(df["is_fraud"].sum())
                result["fraud_analysis"] = {
                    "total_transactions": len(df),
                    "fraud_count": fraud_count,
                    "fraud_rate": round(fraud_count / len(df), 4),
                    "fraud_avg_amount": round(float(df[df["is_fraud"]==1]["amount"].mean()), 2) if "amount" in df.columns else None,
                    "normal_avg_amount": round(float(df[df["is_fraud"]==0]["amount"].mean()), 2) if "amount" in df.columns else None,
                }
                
                # Phân tích theo categorical columns
                cat_cols = ["merchant_category", "country", "time_of_day"] 
                for col in cat_cols:
                    if col in df.columns:
                        fraud_by_col = df.groupby(col)["is_fraud"].agg(["sum", "count", "mean"])
                        fraud_by_col.columns = ["fraud_count", "total", "fraud_rate"]
                        fraud_by_col = fraud_by_col.sort_values("fraud_rate", ascending=False)
                        result["fraud_analysis"][f"fraud_by_{col}"] = fraud_by_col.round(4).to_dict(orient="index")
            
            return json.dumps(result, ensure_ascii=False, indent=2)
        
        except Exception as e:
            return f"Lỗi đọc CSV {file_path}: {str(e)}"


# ─── Tool 2: Đọc Parquet ─────────────────────────────────────────────────────

class ParquetReaderTool(BaseTool):
    name: str = "parquet_reader"
    description: str = (
        "Đọc file Parquet (thường dùng cho big data / Spark output). "
        "Trả về schema, toàn bộ records, và thống kê. "
        "Dùng để đọc existing fraud rules hoặc historical data."
    )
    args_schema: Type[BaseModel] = FilePathInput

    def _run(self, file_path: str) -> str:
        try:
            df = pd.read_parquet(file_path)
            
            result = {
                "file": os.path.basename(file_path),
                "shape": {"rows": len(df), "columns": len(df.columns)},
                "schema": df.dtypes.astype(str).to_dict(),
                "all_records": df.to_dict(orient="records"),
            }
            
            return json.dumps(result, ensure_ascii=False, indent=2)
        
        except Exception as e:
            return f"Lỗi đọc Parquet {file_path}: {str(e)}"


# ─── Tool 3: Đọc PDF / TXT ───────────────────────────────────────────────────

class PDFReaderTool(BaseTool):
    name: str = "pdf_txt_reader"
    description: str = (
        "Đọc nội dung từ file PDF hoặc TXT. "
        "Dùng cho policy documents, fraud guidelines, compliance rules. "
        "Trả về toàn bộ text content đã được clean."
    )
    args_schema: Type[BaseModel] = FilePathInput

    def _run(self, file_path: str) -> str:
        try:
            ext = os.path.splitext(file_path)[1].lower()
            
            if ext == ".txt":
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                return f"=== NỘI DUNG FILE: {os.path.basename(file_path)} ===\n\n{content}"
            
            elif ext == ".pdf":
                try:
                    import pdfplumber
                    text_parts = []
                    with pdfplumber.open(file_path) as pdf:
                        for i, page in enumerate(pdf.pages):
                            text = page.extract_text()
                            if text:
                                text_parts.append(f"--- Trang {i+1} ---\n{text}")
                    content = "\n\n".join(text_parts)
                    return f"=== NỘI DUNG PDF: {os.path.basename(file_path)} ===\n\n{content}"
                except ImportError:
                    return "pdfplumber chưa được cài đặt. Chạy: pip install pdfplumber"
            
            else:
                return f"Định dạng không hỗ trợ: {ext}. Hỗ trợ: .pdf, .txt"
        
        except Exception as e:
            return f"Lỗi đọc file {file_path}: {str(e)}"


# ─── Tool 4: Scan thư mục ────────────────────────────────────────────────────

class DirectoryScannerTool(BaseTool):
    name: str = "directory_scanner"
    description: str = (
        "Quét thư mục và liệt kê tất cả files tài liệu (PDF, CSV, Parquet, TXT). "
        "Dùng trước khi đọc để biết có những files nào cần xử lý."
    )
    args_schema: Type[BaseModel] = DirectoryInput

    def _run(self, directory_path: str, file_types: str = "pdf,csv,parquet,txt") -> str:
        try:
            extensions = [f".{ext.strip().lower()}" for ext in file_types.split(",")]
            found_files = []
            
            for root, _, files in os.walk(directory_path):
                for fname in files:
                    if any(fname.lower().endswith(ext) for ext in extensions):
                        full_path = os.path.join(root, fname)
                        size_kb = os.path.getsize(full_path) / 1024
                        found_files.append({
                            "name": fname,
                            "path": full_path,
                            "type": os.path.splitext(fname)[1].lower(),
                            "size_kb": round(size_kb, 2)
                        })
            
            result = {
                "directory": directory_path,
                "total_files": len(found_files),
                "files": found_files
            }
            return json.dumps(result, ensure_ascii=False, indent=2)
        
        except Exception as e:
            return f"Lỗi scan thư mục: {str(e)}"


# ─── Tool 5: Knowledge Store (in-memory) ─────────────────────────────────────

_knowledge_store: dict = {}

class KnowledgeStoreTool(BaseTool):
    name: str = "knowledge_store"
    description: str = (
        "Lưu kiến thức đã tổng hợp vào knowledge base. "
        "Agent Knowledge Extractor dùng tool này để lưu insights từ tài liệu. "
        "Input: JSON string với keys 'key' và 'content'."
    )

    class ArgsSchema(BaseModel):
        key: str = Field(description="Tên/key để lưu, ví dụ: 'policy_rules', 'transaction_patterns'")
        content: str = Field(description="Nội dung kiến thức cần lưu")
    
    args_schema: Type[BaseModel] = ArgsSchema

    def _run(self, key: str, content: str) -> str:
        _knowledge_store[key] = content
        return f"✅ Đã lưu knowledge với key='{key}' ({len(content)} ký tự)"


class KnowledgeQueryTool(BaseTool):
    name: str = "knowledge_query"
    description: str = (
        "Truy vấn knowledge base để lấy thông tin đã tổng hợp. "
        "Dùng 'list' để xem tất cả keys có sẵn, hoặc tên key cụ thể để lấy nội dung."
    )
    args_schema: Type[BaseModel] = QueryInput

    def _run(self, query: str) -> str:
        if query.strip().lower() == "list":
            if not _knowledge_store:
                return "Knowledge base rỗng. Cần chạy Knowledge Extractor Agent trước."
            keys_info = "\n".join([f"- {k}: {len(v)} ký tự" for k, v in _knowledge_store.items()])
            return f"Knowledge base có {len(_knowledge_store)} entries:\n{keys_info}"
        
        if query in _knowledge_store:
            return f"=== {query} ===\n{_knowledge_store[query]}"
        
        # Tìm partial match
        matches = [k for k in _knowledge_store.keys() if query.lower() in k.lower()]
        if matches:
            results = []
            for k in matches:
                results.append(f"=== {k} ===\n{_knowledge_store[k][:1000]}...")
            return "\n\n".join(results)
        
        all_content = "\n\n".join([f"=== {k} ===\n{v}" for k, v in _knowledge_store.items()])
        return all_content if all_content else "Không tìm thấy thông tin liên quan."
