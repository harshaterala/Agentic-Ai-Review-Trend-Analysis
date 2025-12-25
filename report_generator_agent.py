"""Report Generator Agent - Generates trend reports in multiple formats."""

import os
import csv
from datetime import datetime, timedelta
from typing import List, Dict
import json


class ReportGeneratorAgent:
    """Agent responsible for generating trend reports in various formats."""
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize the report generator agent.
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_reports(
        self,
        trend_table: List[Dict],
        target_date: datetime,
        summary_stats: Dict = None
    ):
        """
        Generate reports in multiple formats.
        
        Args:
            trend_table: List of row dictionaries from trend aggregation
            target_date: Target date T
            summary_stats: Optional summary statistics
        """
        date_str = target_date.strftime('%Y%m%d')
        
        # Generate CSV
        csv_path = os.path.join(self.output_dir, f"trend_report_{date_str}.csv")
        self._generate_csv(trend_table, csv_path)
        
        # Generate Markdown
        md_path = os.path.join(self.output_dir, f"trend_report_{date_str}.md")
        self._generate_markdown(trend_table, md_path, target_date, summary_stats)
        
        # Generate JSON
        json_path = os.path.join(self.output_dir, f"trend_report_{date_str}.json")
        self._generate_json(trend_table, json_path, target_date, summary_stats)
        
        print(f"Reports generated:")
        print(f"  - CSV: {csv_path}")
        print(f"  - Markdown: {md_path}")
        print(f"  - JSON: {json_path}")
    
    def _generate_csv(self, trend_table: List[Dict], filepath: str):
        """Generate CSV report."""
        if not trend_table:
            return
        
        # Get all column names
        columns = ["Topic"] + [col for col in trend_table[0].keys() if col != "Topic"]
        columns = ["Topic"] + sorted([col for col in columns[1:]])  # Sort dates
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            
            for row in trend_table:
                # Reorder columns
                ordered_row = {col: row.get(col, 0) for col in columns}
                writer.writerow(ordered_row)
    
    def _generate_markdown(
        self, 
        trend_table: List[Dict], 
        filepath: str,
        target_date: datetime,
        summary_stats: Dict = None
    ):
        """Generate Markdown report."""
        with open(filepath, 'w', encoding='utf-8') as f:
            # Header
            f.write(f"# App Store Review Trend Analysis Report\n\n")
            f.write(f"**Target Date:** {target_date.strftime('%Y-%m-%d')}\n\n")
            f.write(f"**Analysis Window:** 30 days ({(target_date - timedelta(days=29)).strftime('%Y-%m-%d')} to {target_date.strftime('%Y-%m-%d')})\n\n")
            
            # Summary statistics if available
            if summary_stats:
                f.write("## Summary Statistics\n\n")
                f.write("| Topic | Total Mentions | Average/Day | Max/Day | Days Active |\n")
                f.write("|-------|---------------|-------------|---------|-------------|\n")
                
                for topic_name, stats in sorted(summary_stats.items()):
                    f.write(f"| {topic_name} | {stats['total']} | {stats['average']:.1f} | {stats['max']} | {stats['days_with_mentions']} |\n")
                f.write("\n")
            
            # Trend table
            f.write("## Daily Topic Frequency Trends\n\n")
            
            if not trend_table:
                f.write("No trend data available.\n")
                return
            
            # Get columns
            columns = ["Topic"] + sorted([col for col in trend_table[0].keys() if col != "Topic"])
            
            # Write header
            header_row = "| " + " | ".join(columns) + " |\n"
            f.write(header_row)
            f.write("| " + " | ".join(["---"] * len(columns)) + " |\n")
            
            # Write data rows
            for row in trend_table:
                values = [str(row.get(col, 0)) for col in columns]
                f.write("| " + " | ".join(values) + " |\n")
    
    def _generate_json(
        self,
        trend_table: List[Dict],
        filepath: str,
        target_date: datetime,
        summary_stats: Dict = None
    ):
        """Generate JSON report."""
        report_data = {
            "target_date": target_date.isoformat(),
            "analysis_window_days": 30,
            "summary_statistics": summary_stats or {},
            "trend_table": trend_table
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)

