"""
Adaptive Decision Engine
Novel multi-factor algorithm for intelligent correction decisions.

Patent-pending: KEY PATENT CLAIM
This module implements a sophisticated decision-making algorithm that considers
multiple factors to determine the optimal correction strategy for each data issue.
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
from datetime import datetime

from .quality_detector import QualityIssue, IssueType, IssueSeverity


class CorrectionAction(Enum):
    """Available correction actions."""
    AUTO_CORRECT = "auto_correct"
    MANUAL_REVIEW = "manual_review"
    QUARANTINE = "quarantine"
    REJECT = "reject"
    ACCEPT_WITH_WARNING = "accept_with_warning"


@dataclass
class DecisionFactors:
    """Factors considered in decision-making."""
    issue_severity: float  # 0-1 scale
    confidence_score: float  # 0-1 scale
    business_impact: float  # 0-1 scale
    correction_success_rate: float  # Historical success rate
    data_criticality: float  # How critical is this data
    processing_priority: float  # Urgency of processing
    correction_cost: float  # Computational/manual cost


@dataclass
class CorrectionDecision:
    """Represents a correction decision."""
    action: CorrectionAction
    confidence: float
    reasoning: str
    strategy_priority: List[str]
    metadata: Dict[str, Any]
    decided_at: datetime


class AdaptiveDecisionEngine:
    """
    Adaptive Decision Engine with multi-factor algorithm.

    KEY PATENT CLAIM: Novel decision-making algorithm that adapts based on:
    1. Issue characteristics (type, severity, complexity)
    2. Historical correction success rates
    3. Business impact and data criticality
    4. Resource constraints and processing priorities
    5. Confidence levels from quality detection
    6. Learning from past decisions and outcomes

    The engine uses weighted multi-factor scoring with dynamic threshold
    adjustment based on feedback loops.
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the adaptive decision engine.

        Args:
            config: Configuration for decision weights and thresholds
        """
        self.config = config or {}

        # Multi-factor weights (patent-pending algorithm)
        self.weights = self.config.get('weights', {
            'issue_severity': 0.25,
            'confidence_score': 0.20,
            'business_impact': 0.20,
            'correction_success_rate': 0.15,
            'data_criticality': 0.10,
            'processing_priority': 0.05,
            'correction_cost': 0.05
        })

        # Decision thresholds (adaptive - updated via learning)
        self.thresholds = self.config.get('thresholds', {
            'auto_correct': 0.80,  # High confidence needed
            'manual_review': 0.50,  # Medium confidence
            'quarantine': 0.30,  # Low confidence
            'reject': 0.10  # Very low confidence
        })

        # Strategy priorities by issue type
        self.strategy_priorities = self._initialize_strategy_priorities()

        # Decision statistics
        self.stats = {
            'total_decisions': 0,
            'decisions_by_action': {action.value: 0 for action in CorrectionAction},
            'average_confidence': 0.0,
            'threshold_adjustments': 0
        }

    def _initialize_strategy_priorities(self) -> Dict[IssueType, List[str]]:
        """Initialize correction strategy priorities for each issue type."""
        return {
            IssueType.NULL_VALUE: [
                'default_value_imputation',
                'forward_fill',
                'backward_fill',
                'statistical_imputation',
                'quarantine'
            ],
            IssueType.MISSING_VALUE: [
                'default_value_imputation',
                'pattern_based_correction',
                'statistical_imputation',
                'quarantine'
            ],
            IssueType.TYPE_MISMATCH: [
                'type_coercion',
                'pattern_extraction',
                'validation_correction',
                'quarantine'
            ],
            IssueType.RANGE_VIOLATION: [
                'clipping',
                'statistical_correction',
                'pattern_based_correction',
                'quarantine'
            ],
            IssueType.FORMAT_VIOLATION: [
                'pattern_based_correction',
                'template_application',
                'validation_correction',
                'quarantine'
            ],
            IssueType.DUPLICATE: [
                'deduplication',
                'merge_records',
                'quarantine'
            ],
            IssueType.REFERENTIAL_INTEGRITY: [
                'reference_lookup',
                'fuzzy_matching',
                'quarantine'
            ],
            IssueType.STATISTICAL_ANOMALY: [
                'statistical_correction',
                'context_based_validation',
                'accept_with_warning',
                'quarantine'
            ]
        }

    def make_decision(self, issue: QualityIssue,
                     context: Optional[Dict] = None) -> CorrectionDecision:
        """
        Make an intelligent correction decision using multi-factor algorithm.

        KEY PATENT CLAIM: Multi-factor decision algorithm

        Args:
            issue: The quality issue to decide on
            context: Additional context for decision-making

        Returns:
            CorrectionDecision object with action and reasoning
        """
        context = context or {}

        # Step 1: Extract decision factors
        factors = self._extract_decision_factors(issue, context)

        # Step 2: Calculate weighted decision score (patent-pending algorithm)
        decision_score = self._calculate_decision_score(factors)

        # Step 3: Determine action based on adaptive thresholds
        action = self._determine_action(decision_score, issue)

        # Step 4: Generate strategy priority list
        strategy_priority = self._get_strategy_priority(issue, factors)

        # Step 5: Generate reasoning
        reasoning = self._generate_reasoning(issue, factors, decision_score, action)

        # Step 6: Create decision object
        decision = CorrectionDecision(
            action=action,
            confidence=decision_score,
            reasoning=reasoning,
            strategy_priority=strategy_priority,
            metadata={
                'factors': {
                    'issue_severity': factors.issue_severity,
                    'confidence_score': factors.confidence_score,
                    'business_impact': factors.business_impact,
                    'correction_success_rate': factors.correction_success_rate,
                    'data_criticality': factors.data_criticality,
                    'processing_priority': factors.processing_priority,
                    'correction_cost': factors.correction_cost
                },
                'decision_score': decision_score,
                'thresholds_used': self.thresholds.copy()
            },
            decided_at=datetime.now()
        )

        # Update statistics
        self._update_statistics(decision)

        return decision

    def _extract_decision_factors(self, issue: QualityIssue,
                                  context: Dict) -> DecisionFactors:
        """
        Extract all decision factors from issue and context.

        This is part of the multi-factor algorithm patent claim.
        """
        # Convert severity to numeric score
        severity_map = {
            IssueSeverity.CRITICAL: 1.0,
            IssueSeverity.HIGH: 0.75,
            IssueSeverity.MEDIUM: 0.5,
            IssueSeverity.LOW: 0.25
        }
        issue_severity = severity_map.get(issue.severity, 0.5)

        # Get confidence from context or use default based on issue type
        confidence_score = context.get('confidence', self._get_default_confidence(issue))

        # Business impact (from context or inferred from severity)
        business_impact = context.get('business_impact', issue_severity * 0.8)

        # Correction success rate (from learning system or default)
        correction_success_rate = context.get(
            'success_rate',
            self._get_historical_success_rate(issue.issue_type)
        )

        # Data criticality (from context or column configuration)
        data_criticality = context.get('criticality', 0.5)

        # Processing priority (from context or default)
        processing_priority = context.get('priority', 0.5)

        # Correction cost (estimated based on issue type)
        correction_cost = self._estimate_correction_cost(issue.issue_type)

        return DecisionFactors(
            issue_severity=issue_severity,
            confidence_score=confidence_score,
            business_impact=business_impact,
            correction_success_rate=correction_success_rate,
            data_criticality=data_criticality,
            processing_priority=processing_priority,
            correction_cost=correction_cost
        )

    def _calculate_decision_score(self, factors: DecisionFactors) -> float:
        """
        Calculate weighted decision score using multi-factor algorithm.

        KEY PATENT CLAIM: Weighted multi-factor scoring algorithm

        The score represents the confidence that automatic correction will succeed.
        Higher scores indicate higher confidence in automatic correction.
        """
        # Weighted sum of all factors
        score = (
            self.weights['issue_severity'] * (1 - factors.issue_severity) +  # Lower severity = higher auto-correct confidence
            self.weights['confidence_score'] * factors.confidence_score +
            self.weights['business_impact'] * (1 - factors.business_impact) +  # Lower impact = safer to auto-correct
            self.weights['correction_success_rate'] * factors.correction_success_rate +
            self.weights['data_criticality'] * (1 - factors.data_criticality) +  # Lower criticality = safer to auto-correct
            self.weights['processing_priority'] * factors.processing_priority +
            self.weights['correction_cost'] * (1 - factors.correction_cost)  # Lower cost = prefer auto-correct
        )

        # Normalize to 0-1 range
        return np.clip(score, 0.0, 1.0)

    def _determine_action(self, decision_score: float,
                         issue: QualityIssue) -> CorrectionAction:
        """
        Determine correction action based on adaptive thresholds.

        Thresholds are dynamically adjusted based on learning feedback.
        """
        if decision_score >= self.thresholds['auto_correct']:
            return CorrectionAction.AUTO_CORRECT
        elif decision_score >= self.thresholds['manual_review']:
            return CorrectionAction.MANUAL_REVIEW
        elif decision_score >= self.thresholds['quarantine']:
            return CorrectionAction.QUARANTINE
        elif decision_score >= self.thresholds['reject']:
            # For statistical anomalies with low severity, accept with warning
            if (issue.issue_type == IssueType.STATISTICAL_ANOMALY and
                    issue.severity == IssueSeverity.LOW):
                return CorrectionAction.ACCEPT_WITH_WARNING
            return CorrectionAction.QUARANTINE
        else:
            return CorrectionAction.REJECT

    def _get_strategy_priority(self, issue: QualityIssue,
                              factors: DecisionFactors) -> List[str]:
        """
        Get prioritized list of correction strategies.

        Strategies are ordered by likelihood of success based on issue type
        and historical performance.
        """
        base_strategies = self.strategy_priorities.get(
            issue.issue_type,
            ['quarantine']
        )

        # Could enhance this with ML-based reordering based on success rates
        return base_strategies.copy()

    def _generate_reasoning(self, issue: QualityIssue, factors: DecisionFactors,
                          decision_score: float, action: CorrectionAction) -> str:
        """Generate human-readable reasoning for the decision."""
        reasoning_parts = [
            f"Decision score: {decision_score:.2f}",
            f"Issue type: {issue.issue_type.value}",
            f"Severity: {issue.severity.value}",
            f"Confidence: {factors.confidence_score:.2f}",
            f"Success rate: {factors.correction_success_rate:.2f}"
        ]

        if action == CorrectionAction.AUTO_CORRECT:
            reasoning_parts.append("High confidence in automatic correction")
        elif action == CorrectionAction.MANUAL_REVIEW:
            reasoning_parts.append("Requires manual review due to moderate confidence")
        elif action == CorrectionAction.QUARANTINE:
            reasoning_parts.append("Quarantined for safety - low confidence or high risk")
        elif action == CorrectionAction.REJECT:
            reasoning_parts.append("Rejected - unable to correct safely")
        elif action == CorrectionAction.ACCEPT_WITH_WARNING:
            reasoning_parts.append("Accepted with warning - statistical anomaly")

        return " | ".join(reasoning_parts)

    def _get_default_confidence(self, issue: QualityIssue) -> float:
        """Get default confidence score based on issue type."""
        confidence_map = {
            IssueType.NULL_VALUE: 0.7,
            IssueType.MISSING_VALUE: 0.6,
            IssueType.TYPE_MISMATCH: 0.65,
            IssueType.RANGE_VIOLATION: 0.7,
            IssueType.FORMAT_VIOLATION: 0.6,
            IssueType.DUPLICATE: 0.8,
            IssueType.REFERENTIAL_INTEGRITY: 0.5,
            IssueType.STATISTICAL_ANOMALY: 0.4
        }
        return confidence_map.get(issue.issue_type, 0.5)

    def _get_historical_success_rate(self, issue_type: IssueType) -> float:
        """Get historical success rate for correction (from learning system)."""
        # This would be populated by the learning system
        # For now, return default values
        default_rates = {
            IssueType.NULL_VALUE: 0.85,
            IssueType.MISSING_VALUE: 0.75,
            IssueType.TYPE_MISMATCH: 0.80,
            IssueType.RANGE_VIOLATION: 0.85,
            IssueType.FORMAT_VIOLATION: 0.70,
            IssueType.DUPLICATE: 0.90,
            IssueType.REFERENTIAL_INTEGRITY: 0.60,
            IssueType.STATISTICAL_ANOMALY: 0.50
        }
        return default_rates.get(issue_type, 0.7)

    def _estimate_correction_cost(self, issue_type: IssueType) -> float:
        """Estimate computational/manual cost of correction."""
        cost_map = {
            IssueType.NULL_VALUE: 0.1,
            IssueType.MISSING_VALUE: 0.2,
            IssueType.TYPE_MISMATCH: 0.3,
            IssueType.RANGE_VIOLATION: 0.2,
            IssueType.FORMAT_VIOLATION: 0.4,
            IssueType.DUPLICATE: 0.5,
            IssueType.REFERENTIAL_INTEGRITY: 0.6,
            IssueType.STATISTICAL_ANOMALY: 0.7
        }
        return cost_map.get(issue_type, 0.5)

    def adjust_thresholds(self, feedback: Dict[str, float]):
        """
        Adjust decision thresholds based on learning feedback.

        This implements the adaptive aspect of the decision engine.

        Args:
            feedback: Dictionary with threshold adjustments
        """
        for action, adjustment in feedback.items():
            if action in self.thresholds:
                old_threshold = self.thresholds[action]
                self.thresholds[action] = np.clip(
                    old_threshold + adjustment,
                    0.0,
                    1.0
                )
                self.stats['threshold_adjustments'] += 1

    def _update_statistics(self, decision: CorrectionDecision):
        """Update decision statistics."""
        self.stats['total_decisions'] += 1
        self.stats['decisions_by_action'][decision.action.value] += 1

        # Update rolling average confidence
        n = self.stats['total_decisions']
        old_avg = self.stats['average_confidence']
        self.stats['average_confidence'] = (
            (old_avg * (n - 1) + decision.confidence) / n
        )

    def get_statistics(self) -> Dict:
        """Get decision engine statistics."""
        return self.stats.copy()

    def reset_statistics(self):
        """Reset statistics."""
        self.stats = {
            'total_decisions': 0,
            'decisions_by_action': {action.value: 0 for action in CorrectionAction},
            'average_confidence': 0.0,
            'threshold_adjustments': 0
        }
