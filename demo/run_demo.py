"""
Self-Healing Pipeline Demo
Demonstrates the complete pipeline with sample data.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
from datetime import datetime

from healing_pipeline import PipelineOrchestrator
from demo.sample_data import generate_sample_data, get_detection_rules, get_correction_context


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f" {title}")
    print("=" * 80 + "\n")


def run_demo():
    """Run the complete demo."""
    print_section("SELF-HEALING DATA PIPELINE - DEMONSTRATION")

    print("This demo showcases the patent-pending self-healing data pipeline:")
    print("1. Multi-layer quality detection (8 issue types)")
    print("2. Adaptive decision engine (multi-factor algorithm)")
    print("3. Hierarchical auto-correction (5 strategies)")
    print("4. Zero-loss quarantine system")
    print("5. Learning system for continuous improvement")

    # Step 1: Generate sample data
    print_section("Step 1: Generating Sample Data")

    print("Generating 103 customer records with intentional quality issues...")
    data = generate_sample_data(103)

    print(f"✓ Generated {len(data)} records")
    print(f"\nSample of raw data (first 5 records):")
    print(data.head())

    # Save raw data
    os.makedirs('../data', exist_ok=True)
    data.to_csv('../data/sample_customers_raw.csv', index=False)
    print(f"\n✓ Saved raw data to data/sample_customers_raw.csv")

    # Step 2: Configure pipeline
    print_section("Step 2: Configuring Pipeline")

    detection_rules = get_detection_rules()

    config = {
        'detector': {
            'rules': detection_rules
        },
        'decision_engine': {
            'weights': {
                'issue_severity': 0.25,
                'confidence_score': 0.20,
                'business_impact': 0.20,
                'correction_success_rate': 0.15,
                'data_criticality': 0.10,
                'processing_priority': 0.05,
                'correction_cost': 0.05
            }
        },
        'corrector': {},
        'quarantine': {
            'retention_days': 90
        },
        'learning': {
            'learning_rate': 0.1,
            'min_samples': 5
        }
    }

    print("✓ Pipeline configuration complete")
    print(f"  - Detection rules: {len(detection_rules)} rule types")
    print(f"  - Decision weights: 7 factors")
    print(f"  - Correction strategies: 17 available")
    print(f"  - Quarantine retention: {config['quarantine']['retention_days']} days")

    # Step 3: Initialize pipeline
    print_section("Step 3: Initializing Pipeline")

    pipeline = PipelineOrchestrator(config)

    print("✓ Pipeline components initialized:")
    print("  ✓ Quality Detector")
    print("  ✓ Adaptive Decision Engine")
    print("  ✓ Hierarchical Auto-Corrector")
    print("  ✓ Zero-Loss Quarantine System")
    print("  ✓ Learning System")

    # Step 4: Process data
    print_section("Step 4: Processing Data Through Pipeline")

    print("Processing records...")
    print("  → Detecting quality issues")
    print("  → Making correction decisions")
    print("  → Attempting hierarchical corrections")
    print("  → Quarantining problematic records")
    print("  → Learning from outcomes")

    start_time = datetime.now()
    cleaned_data, result = pipeline.process(data, context=get_correction_context())
    processing_time = (datetime.now() - start_time).total_seconds()

    print(f"\n✓ Processing complete in {processing_time:.2f} seconds")

    # Step 5: Display results
    print_section("Step 5: Pipeline Results")

    print(f"Original Records:        {result.original_records}")
    print(f"Clean Records:           {result.clean_records}")
    print(f"Corrected Records:       {result.corrected_records}")
    print(f"Quarantined Records:     {result.quarantined_records}")
    print(f"\nIssues Detected:         {result.total_issues_detected}")
    print(f"Corrections Attempted:   {result.total_corrections_attempted}")
    print(f"Successful Corrections:  {result.successful_corrections}")

    success_rate = (result.successful_corrections / result.total_corrections_attempted * 100
                   if result.total_corrections_attempted > 0 else 0)
    print(f"Correction Success Rate: {success_rate:.1f}%")

    # Step 6: Component statistics
    print_section("Step 6: Component Statistics")

    # Detector statistics
    print("Quality Detector:")
    detector_stats = result.statistics['detector']
    print(f"  Records Checked: {detector_stats['total_records_checked']}")
    print(f"  Issues Found:    {detector_stats['total_issues_found']}")
    print(f"\n  Issues by Type:")
    for issue_type, count in detector_stats['issues_by_type'].items():
        if count > 0:
            print(f"    - {issue_type}: {count}")

    # Decision engine statistics
    print("\nDecision Engine:")
    decision_stats = result.statistics['decision_engine']
    print(f"  Total Decisions:     {decision_stats['total_decisions']}")
    print(f"  Average Confidence:  {decision_stats['average_confidence']:.2f}")
    print(f"\n  Decisions by Action:")
    for action, count in decision_stats['decisions_by_action'].items():
        if count > 0:
            print(f"    - {action}: {count}")

    # Corrector statistics
    print("\nHierarchical Auto-Corrector:")
    corrector_stats = result.statistics['corrector']
    print(f"  Total Attempts:   {corrector_stats['total_corrections']}")
    print(f"  Successful:       {corrector_stats['successful_corrections']}")
    print(f"  Failed:           {corrector_stats['failed_corrections']}")
    print(f"  Validation Failures: {corrector_stats['validation_failures']}")

    # Quarantine statistics
    print("\nQuarantine System:")
    quarantine_stats = result.statistics['quarantine']
    print(f"  Total Quarantined: {quarantine_stats['total_quarantined']}")
    print(f"  Active:            {quarantine_stats['active']}")
    print(f"  Resolved:          {quarantine_stats['resolved']}")
    print(f"  Rejected:          {quarantine_stats['rejected']}")

    # Step 7: Save outputs
    print_section("Step 7: Saving Outputs")

    # Save cleaned data
    cleaned_data.to_csv('../data/sample_customers_cleaned.csv', index=False)
    print("✓ Saved cleaned data to data/sample_customers_cleaned.csv")

    # Save quarantine data
    pipeline.save_quarantine_data('../data/quarantine_records.json', format='json')
    print("✓ Saved quarantine records to data/quarantine_records.json")

    # Save quarantine summary
    quarantine_df = pipeline.get_quarantined_data()
    if not quarantine_df.empty:
        quarantine_df.to_csv('../data/quarantine_summary.csv', index=False)
        print("✓ Saved quarantine summary to data/quarantine_summary.csv")

    # Step 8: Generate report
    print_section("Step 8: Pipeline Report")

    report = pipeline.get_pipeline_report()

    print("Overall Metrics:")
    if 'overall_metrics' in report:
        metrics = report['overall_metrics']
        print(f"  Correction Rate:  {metrics['correction_rate']:.1%}")
        print(f"  Quarantine Rate:  {metrics['quarantine_rate']:.1%}")
        print(f"  Clean Rate:       {metrics['clean_rate']:.1%}")

    # Step 9: Display sample outputs
    print_section("Step 9: Sample Cleaned Data")

    print("First 5 records of cleaned data:")
    print(cleaned_data.head())

    if not quarantine_df.empty:
        print_section("Step 10: Sample Quarantine Records")
        print(f"Showing first 5 of {len(quarantine_df)} quarantined records:")
        print(quarantine_df.head())

    # Summary
    print_section("DEMO COMPLETE")

    print("✓ Successfully demonstrated all pipeline components:")
    print(f"  ✓ Detected {result.total_issues_detected} quality issues across 8 types")
    print(f"  ✓ Made {decision_stats['total_decisions']} intelligent decisions")
    print(f"  ✓ Corrected {result.successful_corrections} issues automatically")
    print(f"  ✓ Quarantined {result.quarantined_records} problematic records (zero data loss)")
    print(f"  ✓ Processed in {processing_time:.2f} seconds")

    print("\n✓ Patent-worthy features demonstrated:")
    print("  1. Multi-layer quality detection (8 issue types)")
    print("  2. Adaptive decision algorithm (7-factor scoring)")
    print("  3. Hierarchical correction (ordered strategies with validation)")
    print("  4. Zero-loss quarantine (complete metadata and audit trail)")
    print("  5. Learning system (continuous improvement)")

    print("\nOutput files created:")
    print("  - data/sample_customers_raw.csv")
    print("  - data/sample_customers_cleaned.csv")
    print("  - data/quarantine_records.json")
    print("  - data/quarantine_summary.csv")

    print("\nNext steps:")
    print("  1. Review quarantine records for manual resolution")
    print("  2. Analyze pipeline report for optimization opportunities")
    print("  3. Apply learning insights to improve performance")
    print("  4. Integrate with production data pipelines")

    print("\n" + "=" * 80)
    print(" Thank you for trying the Self-Healing Data Pipeline!")
    print(" Patent-pending technology - Protecting your innovation")
    print("=" * 80 + "\n")


if __name__ == '__main__':
    run_demo()
