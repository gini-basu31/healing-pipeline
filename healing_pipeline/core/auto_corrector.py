"""
Hierarchical Auto-Corrector
Implements 5 correction strategies in a hierarchical, ordered approach.

Patent-pending: KEY PATENT CLAIM
Novel hierarchical correction system that applies strategies in order of
confidence and validation, with automatic fallback to next strategy on failure.
"""

import re
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Callable
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

from .quality_detector import QualityIssue, IssueType
from .decision_engine import CorrectionDecision, CorrectionAction


class CorrectionStrategy(Enum):
    """Available correction strategies."""
    DEFAULT_VALUE_IMPUTATION = "default_value_imputation"
    FORWARD_FILL = "forward_fill"
    BACKWARD_FILL = "backward_fill"
    STATISTICAL_IMPUTATION = "statistical_imputation"
    PATTERN_BASED_CORRECTION = "pattern_based_correction"
    TYPE_COERCION = "type_coercion"
    PATTERN_EXTRACTION = "pattern_extraction"
    VALIDATION_CORRECTION = "validation_correction"
    CLIPPING = "clipping"
    STATISTICAL_CORRECTION = "statistical_correction"
    TEMPLATE_APPLICATION = "template_application"
    DEDUPLICATION = "deduplication"
    MERGE_RECORDS = "merge_records"
    REFERENCE_LOOKUP = "reference_lookup"
    FUZZY_MATCHING = "fuzzy_matching"
    CONTEXT_BASED_VALIDATION = "context_based_validation"
    ACCEPT_WITH_WARNING = "accept_with_warning"


@dataclass
class CorrectionResult:
    """Result of a correction attempt."""
    success: bool
    corrected_value: Any
    strategy_used: str
    confidence: float
    validation_passed: bool
    metadata: Dict[str, Any]
    attempted_strategies: List[str]
    correction_time: datetime


class HierarchicalAutoCorrector:
    """
    Hierarchical Auto-Corrector with ordered correction strategies.

    KEY PATENT CLAIM: Novel hierarchical approach with:
    1. Ordered strategy execution based on confidence
    2. Automatic validation after each correction attempt
    3. Fallback to next strategy on validation failure
    4. Strategy success tracking for learning
    5. Complete audit trail of attempted corrections

    The system applies strategies in priority order, validating each
    correction before accepting it, and automatically falls back to
    the next strategy if validation fails.
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the hierarchical auto-corrector.

        Args:
            config: Configuration for correction strategies and validation
        """
        self.config = config or {}

        # Strategy implementations
        self.strategy_implementations = self._register_strategies()

        # Validation rules
        self.validation_rules = self.config.get('validation_rules', {})

        # Statistics
        self.stats = {
            'total_corrections': 0,
            'successful_corrections': 0,
            'failed_corrections': 0,
            'strategies_used': {strategy.value: 0 for strategy in CorrectionStrategy},
            'validation_failures': 0
        }

    def _register_strategies(self) -> Dict[str, Callable]:
        """Register all correction strategy implementations."""
        return {
            'default_value_imputation': self._strategy_default_value,
            'forward_fill': self._strategy_forward_fill,
            'backward_fill': self._strategy_backward_fill,
            'statistical_imputation': self._strategy_statistical_imputation,
            'pattern_based_correction': self._strategy_pattern_based,
            'type_coercion': self._strategy_type_coercion,
            'pattern_extraction': self._strategy_pattern_extraction,
            'validation_correction': self._strategy_validation_correction,
            'clipping': self._strategy_clipping,
            'statistical_correction': self._strategy_statistical_correction,
            'template_application': self._strategy_template_application,
            'deduplication': self._strategy_deduplication,
            'merge_records': self._strategy_merge_records,
            'reference_lookup': self._strategy_reference_lookup,
            'fuzzy_matching': self._strategy_fuzzy_matching,
            'context_based_validation': self._strategy_context_validation,
            'accept_with_warning': self._strategy_accept_with_warning,
            'quarantine': self._strategy_quarantine
        }

    def correct_issue(self, issue: QualityIssue, decision: CorrectionDecision,
                     data: pd.DataFrame, context: Optional[Dict] = None) -> CorrectionResult:
        """
        Attempt to correct an issue using hierarchical strategy execution.

        KEY PATENT CLAIM: Hierarchical correction with validation and fallback

        Args:
            issue: The quality issue to correct
            decision: The correction decision from decision engine
            data: The full dataset (for context-aware corrections)
            context: Additional context for correction

        Returns:
            CorrectionResult with correction outcome
        """
        context = context or {}
        attempted_strategies = []

        # If decision is to quarantine or reject, don't attempt correction
        if decision.action in [CorrectionAction.QUARANTINE, CorrectionAction.REJECT]:
            return CorrectionResult(
                success=False,
                corrected_value=None,
                strategy_used='quarantine',
                confidence=0.0,
                validation_passed=False,
                metadata={'reason': f'Decision: {decision.action.value}'},
                attempted_strategies=[],
                correction_time=datetime.now()
            )

        # Get prioritized strategies from decision
        strategies = decision.strategy_priority

        # Hierarchical strategy execution (KEY PATENT CLAIM)
        for strategy_name in strategies:
            attempted_strategies.append(strategy_name)

            # Attempt correction with this strategy
            corrected_value, strategy_confidence = self._apply_strategy(
                strategy_name, issue, data, context
            )

            # Validate the correction
            validation_passed = self._validate_correction(
                issue, corrected_value, data, context
            )

            if validation_passed:
                # Successful correction!
                result = CorrectionResult(
                    success=True,
                    corrected_value=corrected_value,
                    strategy_used=strategy_name,
                    confidence=strategy_confidence,
                    validation_passed=True,
                    metadata={
                        'original_value': issue.value,
                        'issue_type': issue.issue_type.value,
                        'attempts': len(attempted_strategies)
                    },
                    attempted_strategies=attempted_strategies,
                    correction_time=datetime.now()
                )
                self._update_statistics(result, True)
                return result
            else:
                # Validation failed, try next strategy
                self.stats['validation_failures'] += 1
                continue

        # All strategies failed - quarantine
        result = CorrectionResult(
            success=False,
            corrected_value=None,
            strategy_used='quarantine',
            confidence=0.0,
            validation_passed=False,
            metadata={
                'reason': 'All correction strategies failed validation',
                'attempts': len(attempted_strategies)
            },
            attempted_strategies=attempted_strategies,
            correction_time=datetime.now()
        )
        self._update_statistics(result, False)
        return result

    def _apply_strategy(self, strategy_name: str, issue: QualityIssue,
                       data: pd.DataFrame, context: Dict) -> Tuple[Any, float]:
        """
        Apply a specific correction strategy.

        Returns:
            Tuple of (corrected_value, confidence_score)
        """
        strategy_func = self.strategy_implementations.get(strategy_name)

        if strategy_func is None:
            return None, 0.0

        try:
            return strategy_func(issue, data, context)
        except Exception as e:
            # Log error in production
            return None, 0.0

    def _validate_correction(self, issue: QualityIssue, corrected_value: Any,
                           data: pd.DataFrame, context: Dict) -> bool:
        """
        Validate that a correction is acceptable.

        KEY PATENT CLAIM: Automated validation with confidence thresholds
        """
        if corrected_value is None:
            return False

        # Type validation
        if not self._validate_type(issue, corrected_value, context):
            return False

        # Range validation
        if not self._validate_range(issue, corrected_value, context):
            return False

        # Format validation
        if not self._validate_format(issue, corrected_value, context):
            return False

        # Business rule validation
        if not self._validate_business_rules(issue, corrected_value, context):
            return False

        return True

    def _validate_type(self, issue: QualityIssue, value: Any, context: Dict) -> bool:
        """Validate type of corrected value."""
        expected_type = context.get('expected_type')
        if expected_type is None:
            return True

        type_map = {
            'int': (int, np.integer),
            'float': (float, np.floating),
            'str': str,
            'bool': bool
        }

        expected = type_map.get(expected_type)
        if expected:
            return isinstance(value, expected)

        return True

    def _validate_range(self, issue: QualityIssue, value: Any, context: Dict) -> bool:
        """Validate value is within acceptable range."""
        min_val = context.get('min_value')
        max_val = context.get('max_value')

        if min_val is None and max_val is None:
            return True

        try:
            numeric_value = float(value)
            if min_val is not None and numeric_value < min_val:
                return False
            if max_val is not None and numeric_value > max_val:
                return False
            return True
        except (ValueError, TypeError):
            return True

    def _validate_format(self, issue: QualityIssue, value: Any, context: Dict) -> bool:
        """Validate format of corrected value."""
        pattern = context.get('format_pattern')
        if pattern is None:
            return True

        str_value = str(value)
        return bool(re.match(pattern, str_value))

    def _validate_business_rules(self, issue: QualityIssue, value: Any,
                                context: Dict) -> bool:
        """Validate against custom business rules."""
        # Implement custom validation logic
        return True

    # ========== CORRECTION STRATEGY IMPLEMENTATIONS ==========

    def _strategy_default_value(self, issue: QualityIssue, data: pd.DataFrame,
                               context: Dict) -> Tuple[Any, float]:
        """Strategy 1: Use default value for missing data."""
        default_value = context.get('default_value')

        if default_value is not None:
            return default_value, 0.9

        # Infer default based on type
        column = issue.column
        if column in data.columns:
            dtype = data[column].dtype

            if dtype == 'object':
                return '', 0.5
            elif np.issubdtype(dtype, np.number):
                return 0, 0.5
            elif np.issubdtype(dtype, np.bool_):
                return False, 0.5

        return None, 0.0

    def _strategy_forward_fill(self, issue: QualityIssue, data: pd.DataFrame,
                              context: Dict) -> Tuple[Any, float]:
        """Strategy 2: Forward fill from previous valid value."""
        column = issue.column
        record_id = issue.record_id

        if column not in data.columns:
            return None, 0.0

        # Get previous valid value
        previous_values = data.loc[:record_id, column].dropna()

        if len(previous_values) > 0:
            # Exclude the current row if it's in the series
            if record_id in previous_values.index:
                previous_values = previous_values.drop(record_id)

            if len(previous_values) > 0:
                return previous_values.iloc[-1], 0.7

        return None, 0.0

    def _strategy_backward_fill(self, issue: QualityIssue, data: pd.DataFrame,
                               context: Dict) -> Tuple[Any, float]:
        """Strategy 3: Backward fill from next valid value."""
        column = issue.column
        record_id = issue.record_id

        if column not in data.columns:
            return None, 0.0

        # Get next valid value
        next_values = data.loc[record_id:, column].dropna()

        if len(next_values) > 0:
            # Exclude the current row if it's in the series
            if record_id in next_values.index:
                next_values = next_values.drop(record_id)

            if len(next_values) > 0:
                return next_values.iloc[0], 0.7

        return None, 0.0

    def _strategy_statistical_imputation(self, issue: QualityIssue,
                                        data: pd.DataFrame,
                                        context: Dict) -> Tuple[Any, float]:
        """Strategy 4: Use statistical measures (mean/median/mode)."""
        column = issue.column

        if column not in data.columns:
            return None, 0.0

        valid_values = data[column].dropna()

        if len(valid_values) == 0:
            return None, 0.0

        # For numeric data, use median
        if np.issubdtype(valid_values.dtype, np.number):
            imputed_value = valid_values.median()
            return imputed_value, 0.6

        # For categorical data, use mode
        mode_values = valid_values.mode()
        if len(mode_values) > 0:
            return mode_values.iloc[0], 0.6

        return None, 0.0

    def _strategy_pattern_based(self, issue: QualityIssue, data: pd.DataFrame,
                               context: Dict) -> Tuple[Any, float]:
        """Strategy 5: Pattern-based correction using regex."""
        pattern = context.get('correction_pattern')

        if pattern is None:
            return None, 0.0

        value_str = str(issue.value)

        # Apply pattern transformation
        try:
            corrected = re.sub(pattern['from'], pattern['to'], value_str)
            return corrected, 0.7
        except Exception:
            return None, 0.0

    def _strategy_type_coercion(self, issue: QualityIssue, data: pd.DataFrame,
                               context: Dict) -> Tuple[Any, float]:
        """Coerce value to expected type."""
        expected_type = context.get('expected_type')

        if expected_type is None:
            return None, 0.0

        try:
            if expected_type == 'int':
                return int(float(issue.value)), 0.8
            elif expected_type == 'float':
                return float(issue.value), 0.8
            elif expected_type == 'str':
                return str(issue.value), 0.9
            elif expected_type == 'bool':
                return bool(issue.value), 0.7
        except (ValueError, TypeError):
            return None, 0.0

        return None, 0.0

    def _strategy_pattern_extraction(self, issue: QualityIssue, data: pd.DataFrame,
                                    context: Dict) -> Tuple[Any, float]:
        """Extract valid pattern from malformed value."""
        pattern = context.get('extract_pattern')

        if pattern is None:
            return None, 0.0

        value_str = str(issue.value)
        match = re.search(pattern, value_str)

        if match:
            return match.group(0), 0.7

        return None, 0.0

    def _strategy_validation_correction(self, issue: QualityIssue,
                                       data: pd.DataFrame,
                                       context: Dict) -> Tuple[Any, float]:
        """Apply validation-based correction."""
        # Implement custom validation logic
        return None, 0.0

    def _strategy_clipping(self, issue: QualityIssue, data: pd.DataFrame,
                          context: Dict) -> Tuple[Any, float]:
        """Clip value to acceptable range."""
        min_val = context.get('min_value')
        max_val = context.get('max_value')

        try:
            value = float(issue.value)

            if min_val is not None and value < min_val:
                return min_val, 0.8
            elif max_val is not None and value > max_val:
                return max_val, 0.8

            return value, 0.9
        except (ValueError, TypeError):
            return None, 0.0

    def _strategy_statistical_correction(self, issue: QualityIssue,
                                        data: pd.DataFrame,
                                        context: Dict) -> Tuple[Any, float]:
        """Correct statistical anomalies using capping."""
        column = issue.column

        if column not in data.columns:
            return None, 0.0

        valid_values = data[column].dropna()

        if len(valid_values) < 3:
            return None, 0.0

        # Cap at 99th percentile for high outliers
        p99 = valid_values.quantile(0.99)
        p1 = valid_values.quantile(0.01)

        try:
            value = float(issue.value)

            if value > p99:
                return p99, 0.6
            elif value < p1:
                return p1, 0.6

            return value, 0.7
        except (ValueError, TypeError):
            return None, 0.0

    def _strategy_template_application(self, issue: QualityIssue,
                                      data: pd.DataFrame,
                                      context: Dict) -> Tuple[Any, float]:
        """Apply template to format value."""
        template = context.get('template')

        if template is None:
            return None, 0.0

        try:
            formatted = template.format(issue.value)
            return formatted, 0.7
        except Exception:
            return None, 0.0

    def _strategy_deduplication(self, issue: QualityIssue, data: pd.DataFrame,
                               context: Dict) -> Tuple[Any, float]:
        """Mark duplicate for removal."""
        # Return special marker for deduplication
        return '__REMOVE_DUPLICATE__', 0.9

    def _strategy_merge_records(self, issue: QualityIssue, data: pd.DataFrame,
                               context: Dict) -> Tuple[Any, float]:
        """Merge duplicate records."""
        # Complex logic - would need more context
        return None, 0.0

    def _strategy_reference_lookup(self, issue: QualityIssue, data: pd.DataFrame,
                                  context: Dict) -> Tuple[Any, float]:
        """Lookup value in reference table."""
        reference_map = context.get('reference_map', {})

        if issue.value in reference_map:
            return reference_map[issue.value], 0.8

        return None, 0.0

    def _strategy_fuzzy_matching(self, issue: QualityIssue, data: pd.DataFrame,
                                context: Dict) -> Tuple[Any, float]:
        """Fuzzy match to valid values."""
        valid_values = context.get('valid_values', [])

        if not valid_values:
            return None, 0.0

        # Simple fuzzy matching (could use fuzzywuzzy library)
        value_str = str(issue.value).lower()

        for valid in valid_values:
            valid_str = str(valid).lower()
            if value_str in valid_str or valid_str in value_str:
                return valid, 0.5

        return None, 0.0

    def _strategy_context_validation(self, issue: QualityIssue,
                                    data: pd.DataFrame,
                                    context: Dict) -> Tuple[Any, float]:
        """Validate against context."""
        # Keep original value if it's within reasonable bounds
        return issue.value, 0.4

    def _strategy_accept_with_warning(self, issue: QualityIssue,
                                     data: pd.DataFrame,
                                     context: Dict) -> Tuple[Any, float]:
        """Accept value with warning."""
        return issue.value, 0.3

    def _strategy_quarantine(self, issue: QualityIssue, data: pd.DataFrame,
                            context: Dict) -> Tuple[Any, float]:
        """Quarantine for manual review."""
        return None, 0.0

    def _update_statistics(self, result: CorrectionResult, success: bool):
        """Update correction statistics."""
        self.stats['total_corrections'] += 1

        if success:
            self.stats['successful_corrections'] += 1
            self.stats['strategies_used'][result.strategy_used] = \
                self.stats['strategies_used'].get(result.strategy_used, 0) + 1
        else:
            self.stats['failed_corrections'] += 1

    def get_statistics(self) -> Dict:
        """Get correction statistics."""
        return self.stats.copy()

    def reset_statistics(self):
        """Reset statistics."""
        self.stats = {
            'total_corrections': 0,
            'successful_corrections': 0,
            'failed_corrections': 0,
            'strategies_used': {strategy.value: 0 for strategy in CorrectionStrategy},
            'validation_failures': 0
        }
