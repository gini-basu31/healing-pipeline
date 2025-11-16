"""
Pipeline Orchestrator
Integrates all components into a complete self-healing data pipeline.

This module ties together quality detection, decision making, correction,
quarantine, and learning into a seamless automated workflow.
"""

import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass

from .quality_detector import QualityDetector, QualityIssue, IssueType
from .decision_engine import AdaptiveDecisionEngine, CorrectionDecision, CorrectionAction
from .auto_corrector import HierarchicalAutoCorrector, CorrectionResult
from .quarantine_system import QuarantineSystem, QuarantineRecord
from .learning_system import LearningSystem


@dataclass
class PipelineResult:
    """Result of pipeline processing."""
    original_records: int
    clean_records: int
    corrected_records: int
    quarantined_records: int
    total_issues_detected: int
    total_corrections_attempted: int
    successful_corrections: int
    processing_time: float
    statistics: Dict[str, Any]


class PipelineOrchestrator:
    """
    Pipeline Orchestrator - Integrates all self-healing components.

    This orchestrator manages the complete workflow:
    1. Quality detection across all records
    2. Decision making for each detected issue
    3. Hierarchical correction attempts
    4. Zero-loss quarantine for problematic records
    5. Learning from outcomes
    6. Reporting and analytics

    The pipeline ensures no data is lost while automatically correcting
    what it can and safely isolating what it cannot.
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the pipeline orchestrator.

        Args:
            config: Configuration for all pipeline components
        """
        self.config = config or {}

        # Initialize all components
        self.detector = QualityDetector(
            self.config.get('detector', {})
        )

        self.decision_engine = AdaptiveDecisionEngine(
            self.config.get('decision_engine', {})
        )

        self.corrector = HierarchicalAutoCorrector(
            self.config.get('corrector', {})
        )

        self.quarantine = QuarantineSystem(
            self.config.get('quarantine', {})
        )

        self.learning = LearningSystem(
            self.config.get('learning', {})
        )

        # Pipeline statistics
        self.stats = {
            'total_runs': 0,
            'total_records_processed': 0,
            'total_issues_detected': 0,
            'total_corrections': 0,
            'total_quarantined': 0
        }

    def process(self, data: pd.DataFrame,
               context: Optional[Dict] = None) -> Tuple[pd.DataFrame, PipelineResult]:
        """
        Process data through the complete self-healing pipeline.

        Args:
            data: Input DataFrame to process
            context: Additional context for processing

        Returns:
            Tuple of (cleaned_data, pipeline_result)
        """
        start_time = datetime.now()
        context = context or {}

        # Track metrics
        original_count = len(data)
        corrected_count = 0
        quarantined_count = 0
        total_issues = 0
        total_corrections = 0
        successful_corrections = 0

        # Create a copy for modification
        cleaned_data = data.copy()

        # Store quarantine indices
        quarantine_indices = set()

        # Process each record
        for idx, record in data.iterrows():
            # Step 1: Detect quality issues
            record_df = pd.DataFrame([record])
            issues = self.detector.detect_issues(record_df)

            if not issues:
                # Clean record - no issues
                continue

            total_issues += len(issues)

            # Track correction results for this record
            record_corrections = []
            record_decisions = []

            # Step 2-4: Process each issue
            for issue in issues:
                # Step 2: Make decision
                decision = self.decision_engine.make_decision(issue, context)
                record_decisions.append(decision)

                # Step 3: Attempt correction if appropriate
                if decision.action == CorrectionAction.AUTO_CORRECT:
                    total_corrections += 1

                    # Apply hierarchical correction
                    correction_result = self.corrector.correct_issue(
                        issue, decision, data, context
                    )
                    record_corrections.append(correction_result)

                    if correction_result.success:
                        # Apply correction to data
                        cleaned_data.loc[idx, issue.column] = correction_result.corrected_value
                        successful_corrections += 1

                        # Record outcome for learning
                        self.learning.record_outcome(
                            issue.issue_type,
                            correction_result,
                            True,  # Validation passed
                            context
                        )
                    else:
                        # Correction failed - mark for quarantine
                        quarantine_indices.add(idx)

                elif decision.action in [CorrectionAction.QUARANTINE, CorrectionAction.REJECT]:
                    # Mark for quarantine
                    quarantine_indices.add(idx)

                elif decision.action == CorrectionAction.MANUAL_REVIEW:
                    # Mark for quarantine with manual review flag
                    quarantine_indices.add(idx)

            # Step 5: Quarantine if any issues couldn't be corrected
            if idx in quarantine_indices:
                self.quarantine.quarantine(
                    record=record,
                    issues=issues,
                    decision=record_decisions[0] if record_decisions else None,
                    correction_results=record_corrections if record_corrections else None,
                    context=context
                )
                quarantined_count += 1
            elif record_corrections:
                corrected_count += 1

        # Remove quarantined records from cleaned data
        cleaned_data = cleaned_data.drop(index=list(quarantine_indices))

        # Calculate final statistics
        clean_count = original_count - quarantined_count - corrected_count

        processing_time = (datetime.now() - start_time).total_seconds()

        # Update pipeline statistics
        self.stats['total_runs'] += 1
        self.stats['total_records_processed'] += original_count
        self.stats['total_issues_detected'] += total_issues
        self.stats['total_corrections'] += successful_corrections
        self.stats['total_quarantined'] += quarantined_count

        # Create result object
        result = PipelineResult(
            original_records=original_count,
            clean_records=clean_count,
            corrected_records=corrected_count,
            quarantined_records=quarantined_count,
            total_issues_detected=total_issues,
            total_corrections_attempted=total_corrections,
            successful_corrections=successful_corrections,
            processing_time=processing_time,
            statistics={
                'detector': self.detector.get_statistics(),
                'decision_engine': self.decision_engine.get_statistics(),
                'corrector': self.corrector.get_statistics(),
                'quarantine': self.quarantine.get_statistics(),
                'learning': self.learning.get_statistics()
            }
        )

        return cleaned_data, result

    def apply_learning(self):
        """
        Apply learning insights to improve pipeline performance.

        This method updates thresholds and strategy priorities based on
        learned patterns from historical corrections.
        """
        # Get learning insights
        insights = self.learning.learn_and_update()

        if insights['status'] == 'insufficient_data':
            return insights

        # Apply threshold adjustments
        threshold_adjustments = insights.get('threshold_adjustments', {})
        if threshold_adjustments:
            self.decision_engine.adjust_thresholds(threshold_adjustments)

        return insights

    def get_quarantined_data(self, filters: Optional[Dict] = None) -> pd.DataFrame:
        """
        Get quarantined records as DataFrame.

        Args:
            filters: Optional filters for quarantine records

        Returns:
            DataFrame with quarantined records
        """
        return self.quarantine.export_to_dataframe(filters)

    def get_pipeline_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive pipeline report.

        Returns:
            Dictionary with complete pipeline statistics and insights
        """
        report = {
            'pipeline_statistics': self.stats.copy(),
            'component_statistics': {
                'detector': self.detector.get_statistics(),
                'decision_engine': self.decision_engine.get_statistics(),
                'corrector': self.corrector.get_statistics(),
                'quarantine': self.quarantine.get_statistics(),
                'learning': self.learning.get_statistics()
            },
            'quarantine_summary': self.quarantine.get_recovery_report(),
            'performance_trends': self.learning.get_performance_trends()
        }

        # Calculate overall metrics
        if self.stats['total_records_processed'] > 0:
            report['overall_metrics'] = {
                'correction_rate': self.stats['total_corrections'] / self.stats['total_issues_detected']
                    if self.stats['total_issues_detected'] > 0 else 0.0,
                'quarantine_rate': self.stats['total_quarantined'] / self.stats['total_records_processed'],
                'clean_rate': 1.0 - (self.stats['total_quarantined'] / self.stats['total_records_processed'])
            }

        return report

    def save_quarantine_data(self, filepath: str, format: str = 'json'):
        """
        Save quarantine data to file.

        Args:
            filepath: Path to save file
            format: 'json' or 'csv'
        """
        self.quarantine.save_to_file(filepath, format)

    def export_learning_data(self, filepath: str):
        """
        Export learning data for analysis.

        Args:
            filepath: Path to save learning data
        """
        self.learning.export_learning_data(filepath)

    def configure_detector(self, rules: Dict):
        """
        Update detector rules.

        Args:
            rules: New detection rules
        """
        self.detector.rules.update(rules)

    def reset_statistics(self):
        """Reset all statistics."""
        self.stats = {
            'total_runs': 0,
            'total_records_processed': 0,
            'total_issues_detected': 0,
            'total_corrections': 0,
            'total_quarantined': 0
        }

        self.detector.reset_statistics()
        self.decision_engine.reset_statistics()
        self.corrector.reset_statistics()
        self.quarantine.reset_statistics()
        self.learning.reset_statistics()

    def get_statistics(self) -> Dict:
        """Get pipeline statistics."""
        return self.stats.copy()
