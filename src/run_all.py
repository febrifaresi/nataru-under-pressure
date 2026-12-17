"""Run the full pipeline in order."""
import subprocess, sys
for step in ["ingest_bronze", "silver_panel", "features", "model", "nataru", "figures", "export_dashboard_data"]:
    print(f"\n=== {step} ===", flush=True)
    subprocess.run([sys.executable, "-W", "ignore", f"src/{step}.py"], check=True)
