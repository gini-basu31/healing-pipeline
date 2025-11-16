"""
Learning System
Improves correction performance over time from outcomes and feedback.

Patent-pending component - Part of the adaptive self-healing system.
"""

import json
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
from dataclasses import dataclass

from .quality_detector import IssueType
from .auto_corrector import CorrectionResult


@dataclass
class LearningRecord:
    """Record of a correction outcome for learning."""
    issue_type: str
    strategy_used: str
    success: bool
    confidence: float
    validation_passed: bool
    context_features: Dict[str, Any]
    timestamp: str


class LearningSystem:
    """
    Learning System that improves correction performance over time.

    This system learns from correction outcomes to:
    1. Update strategy success rates
    2. Adjust decision thresholds
    3. Optimize strategy ordering
    4. Improve confidence estimates
    5. Detect patterns in failures

    The system uses statistical analysis and feedback loops to continuously
    improve the self-healing pipeline's performance.
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the learning system.

        Args:
            config: Configuration for learning parameters
        """
        self.config = config or {}

        # Learning records
        self.learning_records = []

        # Success rate tracking by strategy and issue type
        self.success_rates = defaultdict(lambda: defaultdict(lambda: {
            'total': 0,
            'successful': 0,
            'rate': 0.0
        }))

        # Confidence calibration
        self.confidence_calibration = {
            'predicted_confidence': [],
            'actual_success': []
        }

        # Threshold optimization
        self.threshold_performance = {
            'auto_correct': {'precision': [], 'recall': []},
            'manual_review': {'precision': [], 'recall': []},
            'quarantine': {'precision': [], 'recall': []}
        }

        # Learning statistics
        self.stats = {
            'total_feedback': 0,
            'learning_cycles': 0,
            'threshold_updates': 0,
            'strategy_reorderings': 0,
            'average_improvement': 0.0
        }

        # Learning parameters
        self.learning_rate = self.config.get('learning_rate', 0.1)
        self.min_samples_for_learning = self.config.get('min_samples', 10)

    def record_outcome(self, issue_type: IssueType, correction_result: CorrectionResult,
                      actual_success: bool, context: Optional[Dict] = None):
        """
        Record a correction outcome for learning.

        Args:
            issue_type: Type of issue that was corrected
            correction_result: Result from auto-corrector
            actual_success: Whether correction was actually successful
            context: Additional context
        """
        context = context or {}

        # Create learning record
        record = LearningRecord(
            issue_type=issue_type.value,
            strategy_used=correction_result.strategy_used,
            success=actual_success,
            confidence=correction_result.confidence,
            validation_passed=correction_result.validation_passed,
            context_features=context,
            timestamp=datetime.now().isoformat()
        )

        self.learning_records.append(record)

        # Update success rates
        self._update_success_rates(record)

        # Update confidence calibration
        self._update_confidence_calibration(record)

        # Update statistics
        self.stats['total_feedback'] += 1

    def get_strategy_success_rate(self, issue_type: IssueType,
                                  strategy: str) -> float:
        """
        Get learned success rate for a strategy on an issue type.

        Args:
            issue_type: Type of issue
            strategy: Correction strategy

        Returns:
            Success rate (0.0 to 1.0)
        """
        stats = self.success_rates[issue_type.value][strategy]
        return stats['rate']

    def get_optimal_strategy_order(self, issue_type: IssueType,
                                   default_order: List[str]) -> List[str]:
        """
        Get optimized strategy ordering based on learned success rates.

        Args:
            issue_type: Type of issue
            default_order: Default strategy order

        Returns:
            Optimized strategy order
        """
        if issue_type.value not in self.success_rates:
            return default_order

        # Get success rates for all strategies
        strategy_rates = []
        for strategy in default_order:
            rate = self.success_rates[issue_type.value][strategy]['rate']
            total = self.success_rates[issue_type.value][strategy]['total']

            # Only reorder if we have enough samples
            if total >= self.min_samples_for_learning:
                strategy_rates.append((strategy, rate))
            else:
                # Keep default position if insufficient data
                strategy_rates.append((strategy, -1))

        # Sort by success rate (descending), keeping -1 values in original order
        learned_strategies = [s for s, r in strategy_rates if r >= 0]
        default_strategies = [s for s, r in strategy_rates if r < 0]

        learned_sorted = sorted(
            [(s, r) for s, r in strategy_rates if r >= 0],
            key=lambda x: x[1],
            reverse=True
        )

        # Combine: learned strategies (sorted) + default strategies (original order)
        optimized_order = [s for s, _ in learned_sorted]

        # Add strategies that don't have enough samples in original order
        for strategy in default_order:
            if strategy not in optimized_order:
                optimized_order.append(strategy)

        if optimized_order != default_order:
            self.stats['strategy_reorderings'] += 1

        return optimized_order

    def get_threshold_adjustments(self) -> Dict[str, float]:
        """
        Calculate threshold adjustments based on learning.

        Returns:
            Dictionary of threshold adjustments
        """
        adjustments = {}

        # Analyze precision/recall for each threshold
        for action, metrics in self.threshold_performance.items():
            if len(metrics['precision']) < self.min_samples_for_learning:
                continue

            avg_precision = np.mean(metrics['precision'])
            avg_recall = np.mean(metrics['recall'])

            # If precision is low, increase threshold (be more conservative)
            # If recall is low, decrease threshold (be more aggressive)
            if avg_precision < 0.7:
                adjustments[action] = self.learning_rate
            elif avg_recall < 0.7:
                adjustments[action] = -self.learning_rate

        return adjustments

    def learn_and_update(self) -> Dict[str, Any]:
        """
        Perform learning cycle and generate update recommendations.

        Returns:
            Dictionary with learning insights and recommendations
        """
        if len(self.learning_records) < self.min_samples_for_learning:
            return {
                'status': 'insufficient_data',
                'samples': len(self.learning_records),
                'required': self.min_samples_for_learning
            }

        insights = {
            'status': 'learning_complete',
            'samples_analyzed': len(self.learning_records),
            'success_rates': {},
            'threshold_adjustments': {},
            'strategy_recommendations': {},
            'confidence_calibration': {}
        }

        # Analyze success rates by issue type
        for issue_type in self.success_rates:
            insights['success_rates'][issue_type] = {}
            for strategy, stats in self.success_rates[issue_type].items():
                if stats['total'] > 0:
                    insights['success_rates'][issue_type][strategy] = {
                        'rate': stats['rate'],
                        'samples': stats['total']
                    }

        # Get threshold adjustments
        insights['threshold_adjustments'] = self.get_threshold_adjustments()

        # Analyze confidence calibration
        if len(self.confidence_calibration['predicted_confidence']) >= self.min_samples_for_learning:
            predicted = np.array(self.confidence_calibration['predicted_confidence'])
            actual = np.array(self.confidence_calibration['actual_success'])

            # Calculate calibration error
            calibration_error = np.abs(predicted - actual).mean()
            insights['confidence_calibration'] = {
                'error': float(calibration_error),
                'samples': len(predicted)
            }

        # Update learning statistics
        self.stats['learning_cycles'] += 1

        return insights

    def get_performance_trends(self, window_days: int = 7) -> Dict[str, Any]:
        """
        Analyze performance trends over time.

        Args:
            window_days: Number of days to analyze

        Returns:
            Dictionary with trend analysis
        """
        cutoff_date = datetime.now() - timedelta(days=window_days)

        recent_records = [
            r for r in self.learning_records
            if datetime.fromisoformat(r.timestamp) >= cutoff_date
        ]

        if not recent_records:
            return {'status': 'no_recent_data'}

        # Calculate success rate trend
        total = len(recent_records)
        successful = sum(1 for r in recent_records if r.success)
        success_rate = successful / total if total > 0 else 0.0

        # Group by day to show trend
        daily_success = defaultdict(lambda: {'total': 0, 'successful': 0})

        for record in recent_records:
            date = datetime.fromisoformat(record.timestamp).date()
            daily_success[date]['total'] += 1
            if record.success:
                daily_success[date]['successful'] += 1

        trend_data = []
        for date in sorted(daily_success.keys()):
            stats = daily_success[date]
            rate = stats['successful'] / stats['total'] if stats['total'] > 0 else 0.0
            trend_data.append({
                'date': str(date),
                'success_rate': rate,
                'total': stats['total']
            })

        return {
            'status': 'success',
            'window_days': window_days,
            'overall_success_rate': success_rate,
            'total_corrections': total,
            'daily_trends': trend_data
        }

    def export_learning_data(self, filepath: str):
        """
        Export learning data for external analysis.

        Args:
            filepath: Path to save learning data
        """
        data = {
            'learning_records': [
                {
                    'issue_type': r.issue_type,
                    'strategy_used': r.strategy_used,
                    'success': r.success,
                    'confidence': r.confidence,
                    'validation_passed': r.validation_passed,
                    'timestamp': r.timestamp
                }
                for r in self.learning_records
            ],
            'success_rates': dict(self.success_rates),
            'statistics': self.stats
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    def _update_success_rates(self, record: LearningRecord):
        """Update success rate statistics."""
        stats = self.success_rates[record.issue_type][record.strategy_used]

        stats['total'] += 1
        if record.success:
            stats['successful'] += 1

        # Update rate
        stats['rate'] = stats['successful'] / stats['total']

    def _update_confidence_calibration(self, record: LearningRecord):
        """Update confidence calibration data."""
        self.confidence_calibration['predicted_confidence'].append(record.confidence)
        self.confidence_calibration['actual_success'].append(1.0 if record.success else 0.0)

        # Keep only recent samples for calibration
        max_samples = 1000
        if len(self.confidence_calibration['predicted_confidence']) > max_samples:
            self.confidence_calibration['predicted_confidence'] = \
                self.confidence_calibration['predicted_confidence'][-max_samples:]
            self.confidence_calibration['actual_success'] = \
                self.confidence_calibration['actual_success'][-max_samples:]

    def get_statistics(self) -> Dict:
        """Get learning system statistics."""
        return self.stats.copy()

    def reset_statistics(self):
        """Reset statistics."""
        self.stats = {
            'total_feedback': 0,
            'learning_cycles': 0,
            'threshold_updates': 0,
            'strategy_reorderings': 0,
            'average_improvement': 0.0
        }
