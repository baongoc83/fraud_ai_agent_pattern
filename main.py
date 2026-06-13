"""
main.py
Entry point - orchestrate toàn bộ Fraud Rules Generation Crew

Usage:
    # Với OpenAI:
    export OPENAI_API_KEY=sk-...
    python main.py

    # Với Anthropic Claude:
    export ANTHROPIC_API_KEY=sk-ant-...
    python main.py --llm claude

    # Chỉ định thư mục data:
    python main.py --data-dir ./my_data_folder
"""
import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Thêm root vào Python path
sys.path.insert(0, str(Path(__file__).parent))


def get_llm(provider: str = "openai"):
    """Khởi tạo LLM dựa trên provider
    
    LƯU Ý:
    - Dùng prefix "anthropic/" để route qua LiteLLM, tránh strict tools error
      mà CrewAI native Anthropic provider gặp với model cũ.
    - Nếu muốn dùng native provider, đổi sang model 4.5+ (vd: claude-sonnet-4-5-20250929)
    """
    from crewai import LLM
    
    if provider == "claude" or provider == "anthropic":
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY chưa được set trong .env")
        
        # Cho phép override model qua env var
        model_name = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5-20250929")
        
        # Tự động thêm prefix "anthropic/" nếu chưa có → route qua LiteLLM
        if not model_name.startswith("anthropic/"):
            model_name = f"anthropic/{model_name}"
        
        return LLM(
            model=model_name,
            api_key=api_key,
            temperature=0.3,
        )
    
    elif provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY chưa được set trong .env")
        
        model_name = os.getenv("OPENAI_MODEL", "gpt-4o")
        if not model_name.startswith("openai/"):
            model_name = f"openai/{model_name}"
        
        return LLM(
            model=model_name,
            api_key=api_key,
            temperature=0.3,
        )
    
    else:
        raise ValueError(f"Provider không hỗ trợ: {provider}. Dùng 'openai' hoặc 'claude'")


def run_crew(data_directory: str, llm_provider: str = "openai"):
    """Chạy toàn bộ Fraud Rules Generation workflow"""
    from crewai import Crew, Process
    from agents.fraud_agents import (
        create_knowledge_extractor_agent,
        create_fraud_rule_builder_agent,
    )
    from tasks.fraud_tasks import (
        create_knowledge_extraction_task,
        create_fraud_rule_building_task,
    )
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text

    console = Console()
    
    # ── Banner ────────────────────────────────────────────────────────────────
    console.print(Panel(
        Text("🛡️  FRAUD RULES GENERATION CREW", style="bold cyan", justify="center"),
        subtitle="Powered by CrewAI + Multi-Agent System",
        border_style="cyan"
    ))
    console.print(f"[yellow]📁 Data directory:[/yellow] {data_directory}")
    console.print(f"[yellow]🤖 LLM Provider:[/yellow] {llm_provider}\n")
    
    # ── Khởi tạo LLM ─────────────────────────────────────────────────────────
    console.print("[bold]Khởi tạo LLM...[/bold]")
    llm = get_llm(llm_provider)
    console.print(f"[green]✅ LLM ready: {llm.model}[/green]\n")
    
    # ── Tạo Agents ───────────────────────────────────────────────────────────
    console.print("[bold]Tạo agents...[/bold]")
    
    knowledge_extractor = create_knowledge_extractor_agent(llm)
    fraud_rule_builder = create_fraud_rule_builder_agent(llm)
    
    console.print("[green]✅ Agent 1: Knowledge Extractor[/green]")
    console.print("[green]✅ Agent 2: Fraud Rule Builder[/green]\n")
    
    # ── Tạo Tasks ────────────────────────────────────────────────────────────
    task1 = create_knowledge_extraction_task(knowledge_extractor, data_directory)
    task2 = create_fraud_rule_building_task(fraud_rule_builder)
    
    # ── Khởi tạo Crew ────────────────────────────────────────────────────────
    crew = Crew(
        agents=[knowledge_extractor, fraud_rule_builder],
        tasks=[task1, task2],
        process=Process.sequential,   # Agent 1 chạy xong → Agent 2 dùng kết quả
        verbose=True,
        memory=False,                 # Dùng custom knowledge store thay vì built-in memory
    )
    
    # ── Chạy Crew ────────────────────────────────────────────────────────────
    console.print("[bold cyan]🚀 Bắt đầu chạy Crew...[/bold cyan]\n")
    console.print("=" * 60)
    
    result = crew.kickoff()
    
    # ── Kết quả ──────────────────────────────────────────────────────────────
    console.print("\n" + "=" * 60)
    console.print(Panel(
        "[bold green]✅ CREW HOÀN THÀNH![/bold green]",
        border_style="green"
    ))
    
    output_path = Path("output/fraud_rules.md")
    if output_path.exists():
        console.print(f"[green]📄 Fraud rules đã được lưu tại: {output_path}[/green]")
    
    console.print("\n[bold]📊 Tóm tắt kết quả:[/bold]")
    console.print(str(result)[:2000] if len(str(result)) > 2000 else str(result))
    
    return result


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Fraud Rules Generation Crew - Multi-Agent System"
    )
    parser.add_argument(
        "--data-dir",
        default="./sample_data",
        help="Thư mục chứa tài liệu (PDF, CSV, Parquet). Default: ./sample_data"
    )
    parser.add_argument(
        "--llm",
        default="openai",
        choices=["openai", "claude", "anthropic"],
        help="LLM provider. Default: openai"
    )
    
    args = parser.parse_args()
    
    # Kiểm tra thư mục tồn tại
    if not os.path.exists(args.data_dir):
        print(f"❌ Thư mục không tồn tại: {args.data_dir}")
        sys.exit(1)
    
    # Tạo output directory
    os.makedirs("output", exist_ok=True)
    
    try:
        run_crew(
            data_directory=args.data_dir,
            llm_provider=args.llm,
        )
    except KeyboardInterrupt:
        print("\n⚠️  Đã dừng bởi người dùng")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        raise
