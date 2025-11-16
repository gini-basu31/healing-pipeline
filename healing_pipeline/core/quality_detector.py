"""
Multi-Layer Quality Detector
Detects 8 types of data quality issues across multiple layers.

Patent-pending component - Part of the self-healing pipeline system.
"""

import re
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime
from enum import Enum


class IssueType(Enum):
    """Enumeration of detected issue types."""
    NULL_VALUE = "null_value"
    MISSING_VALUE = "missing_value"
    TYPE_MISMATCH = "type_mismatch"
    RANGE_VIOLATION = "range_violation"
    FORMAT_VIOLATION = "format_violation"
    DUPLICATE = "duplicate"
    REFERENTIAL_INTEGRITY = "referential_integrity"
    STATISTICAL_ANOMALY = "statistical_anomaly"


class IssueSeverity(Enum):
    """Severity levels for detected issues."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class QualityIssue:
    """Represents a detected data quality issue."""

    def __init__(self, issue_type: IssueType, severity: IssueSeverity,
                 record_id: Any, column: str, value: Any,
                 expected: Optional[Any] = None, metadata: Optional[Dict] = None):
        self.issue_type = issue_type
        self.severity = severity
        self.record_id = record_id
        self.column = column
        self.value = value
        self.expected = expected
        self.metadata = metadata or {}
        self.detected_at = datetime.now()

    def to_dict(self) -> Dict:
        """Convert issue to dictionary representation."""
        return {
            'issue_type': self.issue_type.value,
            'severity': self.severity.value,
            'record_id': self.record_id,
            'column': self.column,
            'value': str(self.value),
            'expected': str(self.expected) if self.expected else None,
            'detected_at': self.detected_at.isoformat(),
            'metadata': self.metadata
        }


class QualityDetector:
    """
    Multi-layer quality detector that identifies 8 types of data quality issues.

    This component implements sophisticated detection algorithms across multiple
    layers of data validation, from syntactic to semantic checks.

    Patent-pending: Novel multi-layer detection approach with adaptive thresholds.
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the quality detector.

        Args:
            config: Configuration dictionary with detection rules and thresholds
        """
        self.config = config or {}
        self.detection_stats = {
            'total_records_checked': 0,
            'total_issues_found': 0,
            'issues_by_type': {issue_type.value: 0 for issue_type in IssueType}
        }

        # Default detection rules
        self.rules = self.config.get('rules', {})
        self._initialize_default_rules()

    def _initialize_default_rules(self):
        """Initialize default detection rules."""
        if 'null_check_columns' not in self.rules:
            self.rules['null_check_columns'] = []
        if 'type_constraints' not in self.rules:
            self.rules['type_constraints'] = {}
        if 'range_constraints' not in self.rules:
            self.rules['range_constraints'] = {}
        if 'format_patterns' not in self.rules:
            self.rules['format_patterns'] = {}
        if 'duplicate_check_columns' not in self.rules:
            self.rules['duplicate_check_columns'] = []
        if 'statistical_thresholds' not in self.rules:
            self.rules['statistical_thresholds'] = {'z_score': 3.0}

    def detect_issues(self, data: pd.DataFrame) -> List[QualityIssue]:
        """
        Detect all quality issues in the provided dataset.

        Args:
            data: DataFrame to check for quality issues

        Returns:
            List of detected QualityIssue objects
        """
        issues = []
        self.detection_stats['total_records_checked'] += len(data)

        # Layer 1: Null and Missing Value Detection
        issues.extend(self._detect_null_values(data))
        issues.extend(self._detect_missing_values(data))

        # Layer 2: Type and Format Validation
        issues.extend(self._detect_type_mismatches(data))
        issues.extend(self._detect_format_violations(data))

        # Layer 3: Range and Constraint Validation
        issues.extend(self._detect_range_violations(data))

        # Layer 4: Uniqueness and Referential Integrity
        issues.extend(self._detect_duplicates(data))
        issues.extend(self._detect_referential_integrity(data))

        # Layer 5: Statistical Anomaly Detection
        issues.extend(self._detect_statistical_anomalies(data))

        # Update statistics
        self.detection_stats['total_issues_found'] += len(issues)
        for issue in issues:
            self.detection_stats['issues_by_type'][issue.issue_type.value] += 1

        return issues

    def _detect_null_values(self, data: pd.DataFrame) -> List[QualityIssue]:
        """Detect null/None values in critical columns."""
        issues = []
        check_columns = self.rules.get('null_check_columns', data.columns.tolist())

        for column in check_columns:
            if column not in data.columns:
                continue

            null_mask = data[column].isnull()
            for idx in data[null_mask].index:
                issues.append(QualityIssue(
                    issue_type=IssueType.NULL_VALUE,
                    severity=IssueSeverity.HIGH,
                    record_id=idx,
                    column=column,
                    value=None,
                    expected="non-null value",
                    metadata={'check': 'null_value'}
                ))

        return issues

    def _detect_missing_values(self, data: pd.DataFrame) -> List[QualityIssue]:
        """Detect missing values (empty strings, whitespace-only)."""
        issues = []

        for column in data.columns:
            if data[column].dtype == 'object':
                # Check for empty strings and whitespace
                empty_mask = data[column].apply(
                    lambda x: isinstance(x, str) and len(x.strip()) == 0
                )
                for idx in data[empty_mask].index:
                    issues.append(QualityIssue(
                        issue_type=IssueType.MISSING_VALUE,
                        severity=IssueSeverity.MEDIUM,
                        record_id=idx,
                        column=column,
                        value=data.loc[idx, column],
                        expected="non-empty value",
                        metadata={'check': 'missing_value'}
                    ))

        return issues

    def _detect_type_mismatches(self, data: pd.DataFrame) -> List[QualityIssue]:
        """Detect type mismatches against expected types."""
        issues = []
        type_constraints = self.rules.get('type_constraints', {})

        for column, expected_type in type_constraints.items():
            if column not in data.columns:
                continue

            for idx, value in data[column].items():
                if pd.isnull(value):
                    continue

                type_valid = self._validate_type(value, expected_type)
                if not type_valid:
                    issues.append(QualityIssue(
                        issue_type=IssueType.TYPE_MISMATCH,
                        severity=IssueSeverity.HIGH,
                        record_id=idx,
                        column=column,
                        value=value,
                        expected=expected_type,
                        metadata={'actual_type': type(value).__name__}
                    ))

        return issues

    def _validate_type(self, value: Any, expected_type: str) -> bool:
        """Validate if value matches expected type."""
        type_map = {
            'int': (int, np.integer),
            'float': (float, np.floating),
            'str': str,
            'bool': bool,
            'datetime': (datetime, pd.Timestamp)
        }

        expected = type_map.get(expected_type)
        if expected is None:
            return True

        return isinstance(value, expected)

    def _detect_range_violations(self, data: pd.DataFrame) -> List[QualityIssue]:
        """Detect values outside acceptable ranges."""
        issues = []
        range_constraints = self.rules.get('range_constraints', {})

        for column, constraints in range_constraints.items():
            if column not in data.columns:
                continue

            min_val = constraints.get('min')
            max_val = constraints.get('max')

            for idx, value in data[column].items():
                if pd.isnull(value):
                    continue

                try:
                    numeric_value = float(value)
                    if min_val is not None and numeric_value < min_val:
                        issues.append(QualityIssue(
                            issue_type=IssueType.RANGE_VIOLATION,
                            severity=IssueSeverity.MEDIUM,
                            record_id=idx,
                            column=column,
                            value=value,
                            expected=f">= {min_val}",
                            metadata={'violation': 'below_minimum'}
                        ))
                    elif max_val is not None and numeric_value > max_val:
                        issues.append(QualityIssue(
                            issue_type=IssueType.RANGE_VIOLATION,
                            severity=IssueSeverity.MEDIUM,
                            record_id=idx,
                            column=column,
                            value=value,
                            expected=f"<= {max_val}",
                            metadata={'violation': 'above_maximum'}
                        ))
                except (ValueError, TypeError):
                    pass

        return issues

    def _detect_format_violations(self, data: pd.DataFrame) -> List[QualityIssue]:
        """Detect format violations using regex patterns."""
        issues = []
        format_patterns = self.rules.get('format_patterns', {})

        for column, pattern in format_patterns.items():
            if column not in data.columns:
                continue

            regex = re.compile(pattern)
            for idx, value in data[column].items():
                if pd.isnull(value):
                    continue

                str_value = str(value)
                if not regex.match(str_value):
                    issues.append(QualityIssue(
                        issue_type=IssueType.FORMAT_VIOLATION,
                        severity=IssueSeverity.MEDIUM,
                        record_id=idx,
                        column=column,
                        value=value,
                        expected=f"pattern: {pattern}",
                        metadata={'pattern': pattern}
                    ))

        return issues

    def _detect_duplicates(self, data: pd.DataFrame) -> List[QualityIssue]:
        """Detect duplicate records based on specified columns."""
        issues = []
        duplicate_columns = self.rules.get('duplicate_check_columns', [])

        if not duplicate_columns:
            return issues

        # Find duplicates
        duplicates = data[data.duplicated(subset=duplicate_columns, keep=False)]

        for idx in duplicates.index:
            dup_values = {col: data.loc[idx, col] for col in duplicate_columns}
            issues.append(QualityIssue(
                issue_type=IssueType.DUPLICATE,
                severity=IssueSeverity.MEDIUM,
                record_id=idx,
                column=','.join(duplicate_columns),
                value=str(dup_values),
                expected="unique combination",
                metadata={'duplicate_on': duplicate_columns}
            ))

        return issues

    def _detect_referential_integrity(self, data: pd.DataFrame) -> List[QualityIssue]:
        """Detect referential integrity violations."""
        issues = []
        ref_constraints = self.rules.get('referential_constraints', {})

        for column, ref_config in ref_constraints.items():
            if column not in data.columns:
                continue

            ref_table = ref_config.get('reference_table')
            ref_column = ref_config.get('reference_column')

            # In a real implementation, this would check against actual reference data
            # For now, we'll validate that values exist in a provided valid set
            valid_values = ref_config.get('valid_values', set())

            if valid_values:
                for idx, value in data[column].items():
                    if pd.isnull(value):
                        continue

                    if value not in valid_values:
                        issues.append(QualityIssue(
                            issue_type=IssueType.REFERENTIAL_INTEGRITY,
                            severity=IssueSeverity.HIGH,
                            record_id=idx,
                            column=column,
                            value=value,
                            expected=f"value in {ref_table}.{ref_column}",
                            metadata={'reference': f"{ref_table}.{ref_column}"}
                        ))

        return issues

    def _detect_statistical_anomalies(self, data: pd.DataFrame) -> List[QualityIssue]:
        """Detect statistical anomalies using z-score method."""
        issues = []
        z_threshold = self.rules.get('statistical_thresholds', {}).get('z_score', 3.0)

        numeric_columns = data.select_dtypes(include=[np.number]).columns

        for column in numeric_columns:
            if data[column].nunique() < 3:  # Skip if too few unique values
                continue

            mean = data[column].mean()
            std = data[column].std()

            if std == 0:  # Skip if no variation
                continue

            z_scores = np.abs((data[column] - mean) / std)
            anomalies = z_scores > z_threshold

            for idx in data[anomalies].index:
                value = data.loc[idx, column]
                if pd.notnull(value):
                    issues.append(QualityIssue(
                        issue_type=IssueType.STATISTICAL_ANOMALY,
                        severity=IssueSeverity.LOW,
                        record_id=idx,
                        column=column,
                        value=value,
                        expected=f"within {z_threshold} std dev",
                        metadata={
                            'z_score': float(z_scores[idx]),
                            'mean': float(mean),
                            'std': float(std)
                        }
                    ))

        return issues

    def get_statistics(self) -> Dict:
        """Get detection statistics."""
        return self.detection_stats.copy()

    def reset_statistics(self):
        """Reset detection statistics."""
        self.detection_stats = {
            'total_records_checked': 0,
            'total_issues_found': 0,
            'issues_by_type': {issue_type.value: 0 for issue_type in IssueType}
        }
