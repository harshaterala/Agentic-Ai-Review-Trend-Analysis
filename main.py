"""Main orchestration script for App Store Review Trend Analysis."""

import argparse
import os
from datetime import datetime, timedelta
from typing import Dict, List

from agents.ingestion_agent import ReviewIngestionAgent
from agents.preprocessing_agent import PreprocessingAgent
from agents.topic_discovery_agent import TopicDiscoveryAgent
from agents.topic_canonicalization_agent import TopicCanonicalizationAgent
from agents.trend_aggregation_agent import TrendAggregationAgent
from agents.report_generator_agent import ReportGeneratorAgent
from agents.topic_memory import TopicMemory, Topic


def main():
    """Main orchestration function."""
    parser = argparse.ArgumentParser(
        description="App Store Review Trend Analysis using Agentic AI"
    )
    parser.add_argument(
        "--app-url",
        type=str,
        default="com.swiggy.android",
        help="Google Play Store app URL or app ID (default: com.swiggy.android)"
    )
    parser.add_argument(
        "--target-date",
        type=str,
        default=None,
        help="Target date T in YYYY-MM-DD format (default: today)"
    )
    parser.add_argument(
        "--start-date",
        type=str,
        default="2024-06-01",
        help="Start date for review ingestion in YYYY-MM-DD format (default: 2024-06-01)"
    )
    parser.add_argument(
        "--ontology-path",
        type=str,
        default="ontology/topic_memory.json",
        help="Path to topic memory/ontology file"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output",
        help="Output directory for reports"
    )
    
    args = parser.parse_args()
    
    # Parse dates
    if args.target_date:
        target_date = datetime.strptime(args.target_date, '%Y-%m-%d')
    else:
        target_date = datetime.now()
    
    start_date = datetime.strptime(args.start_date, '%Y-%m-%d')
    
    # Validate date range
    if start_date > target_date:
        raise ValueError("Start date must be before or equal to target date")
    
    print("=" * 80)
    print("App Store Review Trend Analysis - Agentic AI Pipeline")
    print("=" * 80)
    print(f"App: {args.app_url}")
    print(f"Start Date: {start_date.strftime('%Y-%m-%d')}")
    print(f"Target Date: {target_date.strftime('%Y-%m-%d')}")
    print(f"Analysis Window: 30 days ending on {target_date.strftime('%Y-%m-%d')}")
    print("=" * 80)
    print()
    
    # Initialize agents
    print("[1/7] Initializing agents...")
    ingestion_agent = ReviewIngestionAgent(args.app_url)
    preprocessing_agent = PreprocessingAgent()
    topic_memory = TopicMemory(args.ontology_path)
    topic_discovery_agent = TopicDiscoveryAgent()
    canonicalization_agent = TopicCanonicalizationAgent(topic_memory)
    trend_aggregation_agent = TrendAggregationAgent(window_days=30)
    report_generator_agent = ReportGeneratorAgent(args.output_dir)
    print("✓ Agents initialized\n")
    
    # Step 1: Ingest reviews
    print(f"[2/7] Ingesting reviews from {start_date.strftime('%Y-%m-%d')} to {target_date.strftime('%Y-%m-%d')}...")
    reviews_by_date = ingestion_agent.fetch_reviews_date_range(start_date, target_date)
    total_reviews = sum(len(reviews) for reviews in reviews_by_date.values())
    print(f"✓ Ingested {total_reviews} reviews across {len(reviews_by_date)} days\n")
    
    # Step 2: Preprocess reviews
    print("[3/7] Preprocessing reviews...")
    processed_reviews_by_date = {}
    for date_key, reviews in reviews_by_date.items():
        processed = preprocessing_agent.process_reviews(reviews)
        processed_reviews_by_date[date_key] = processed
    total_processed = sum(len(reviews) for reviews in processed_reviews_by_date.values())
    print(f"✓ Preprocessed {total_processed} reviews\n")
    
    # Step 3: Extract topics
    print("[4/7] Extracting topics from reviews...")
    extracted_topics_by_date = {}
    for date_key, processed_reviews in processed_reviews_by_date.items():
        extracted = topic_discovery_agent.extract_topics(processed_reviews)
        extracted_topics_by_date[date_key] = extracted
    total_extracted = sum(len(topics) for topics in extracted_topics_by_date.values())
    print(f"✓ Extracted {total_extracted} topic statements\n")
    
    # Step 4: Canonicalize topics
    print("[5/7] Canonicalizing topics (mapping to canonical names)...")
    canonicalized_topics_by_date = {}
    for date_key, extracted_topics in extracted_topics_by_date.items():
        canonicalized = canonicalization_agent.canonicalize(extracted_topics)
        canonicalized_topics_by_date[date_key] = canonicalized
    print(f"✓ Canonicalized topics (total unique topics: {len(topic_memory.get_all_topics())})\n")
    
    # Step 5: Aggregate trends
    print("[6/7] Aggregating trend data...")
    trend_data = trend_aggregation_agent.aggregate_trends(
        canonicalized_topics_by_date,
        target_date
    )
    trend_table = trend_aggregation_agent.get_trend_table(trend_data, target_date)
    summary_stats = trend_aggregation_agent.get_summary_statistics(trend_data)
    print(f"✓ Aggregated trends for {len(trend_table)} topics across 30 days\n")
    
    # Step 6: Generate reports
    print("[7/7] Generating reports...")
    report_generator_agent.generate_reports(
        trend_table,
        target_date,
        summary_stats
    )
    print("✓ Reports generated\n")
    
    # Final summary
    print("=" * 80)
    print("Pipeline Execution Complete")
    print("=" * 80)
    print(f"Total reviews processed: {total_reviews}")
    print(f"Total topics discovered: {len(topic_memory.get_all_topics())}")
    print(f"Trend table rows: {len(trend_table)}")
    print(f"Reports saved to: {args.output_dir}/")
    print("=" * 80)


if __name__ == "__main__":
    main()

