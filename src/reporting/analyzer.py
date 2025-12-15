from typing import Dict, List, Tuple
from src.core.models import ExecutionMetrics, BenchmarkConfig

def compare_results(baseline: Dict[str, ExecutionMetrics], candidate: Dict[str, ExecutionMetrics], config: List[BenchmarkConfig]) -> Tuple[str, str]:
    """
    Compares baseline and candidate metrics.
    Returns: (conclusion, markdown_report)
    conclusion: 'success' or 'failure'
    """
    report_lines = ["## SQL Performance Report"]
    report_lines.append("| Benchmark | Status | Time (Base) | Time (PR) | Delta |")
    report_lines.append("|---|---|---|---|---|")
    
    failed = False
    
    for bench in config:
        name = bench.name
        base_metric = baseline.get(name)
        cand_metric = candidate.get(name)
        
        if not cand_metric:
            report_lines.append(f"| {name} | ⚠️ Missing Result | - | - | - |")
            continue

        if not base_metric:
            # New benchmark case
            report_lines.append(f"| {name} | 🆕 New | - | {cand_metric.duration_seconds:.4f}s | - |")
            continue
            
        if not cand_metric.success:
            report_lines.append(f"| {name} | ❌ Error | - | - | {cand_metric.error_message} |")
            failed = True
            continue

        # Calculate Delta
        delta_time = cand_metric.duration_seconds - base_metric.duration_seconds
        delta_pct = (delta_time / base_metric.duration_seconds) * 100 if base_metric.duration_seconds > 0 else 0
        
        # Threshold Check (Default 10%)
        threshold = 10.0
        if bench.thresholds and bench.thresholds.get("max_time_increase"):
            # Parse "15%" -> 15.0
            t_str = bench.thresholds["max_time_increase"].replace("%", "")
            try:
                threshold = float(t_str)
            except ValueError:
                pass
        
        status_icon = "✅"
        if delta_pct > threshold:
            status_icon = "cx" # Red X
            failed = True
        elif delta_pct > 0:
            status_icon = "⚠️" # Warning for any increase
            
        report_lines.append(f"| {name} | {status_icon} | {base_metric.duration_seconds:.4f}s | {cand_metric.duration_seconds:.4f}s | {delta_pct:+.2f}% |")

    conclusion = "failure" if failed else "success"
    return conclusion, "\n".join(report_lines)
