import os
import json
import csv

def generate_reports(results: list, output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    
    json_path = os.path.join(output_dir, "benchmark_results.json")
    csv_path = os.path.join(output_dir, "benchmark_matrix.csv")
    md_path = os.path.join(output_dir, "benchmark_report.md")
    
    # 1. Save JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Saved JSON report to {json_path}")
    
    # 2. Save CSV
    fieldnames = [
        "engine", "protocol", "concurrency", "requests_per_sec", 
        "latency_p50_ms", "latency_p90_ms", "latency_p95_ms", "latency_p99_ms",
        "error_rate_pct", "cold_start_sec", "docker_image_mb"
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow({k: row.get(k, "") for k in fieldnames})
    print(f"Saved CSV matrix to {csv_path}")
    
    # 3. Save Markdown
    md_content = []
    md_content.append("# 🚀 Production-Grade LLM Intent Router Benchmark Report\n")
    md_content.append("## Benchmark Summary Matrix\n")
    md_content.append("| Engine | Protocol | VU | RPS | P50 (ms) | P95 (ms) | P99 (ms) | Error Rate | Cold Start | Image Size |")
    md_content.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    
    for r in results:
        md_content.append(
            f"| **{r.get('engine')}** | {r.get('protocol').upper()} | {r.get('concurrency')} | "
            f"**{r.get('requests_per_sec', 0.0):.1f}** | {r.get('latency_p50_ms', 0.0):.2f} | "
            f"{r.get('latency_p95_ms', 0.0):.2f} | {r.get('latency_p99_ms', 0.0):.2f} | "
            f"{r.get('error_rate_pct', 0.0):.2f}% | {r.get('cold_start_sec', 0.0):.2f}s | "
            f"{r.get('docker_image_mb', 0.0):.1f} MB |"
        )
        
    md_content.append("\n---\n")
    md_content.append("### Key Takeaways & Performance Insights\n")
    md_content.append("1. **PyTorch vs ONNX Runtime**: ONNX Runtime memberikan penurunan latensi signifikan pada CPU.")
    md_content.append("2. **REST (FastAPI) vs gRPC**: gRPC mengurangi overhead jaringan HTTP/1.1 serialization dan memanfaatkan pemrosesan HTTP/2 streaming.")
    md_content.append("3. **FP32 vs INT8 Quantization**: Dynamic 8-bit quantization memotong penggunaan memori dan ukuran disk dengan penurunan akurasi yang minimal.")
    
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_content) + "\n")
    print(f"Saved Markdown report to {md_path}")
