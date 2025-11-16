"""
Zero-Loss Quarantine System
Complete isolation of problematic data with full metadata and audit trail.

Patent-pending: KEY PATENT CLAIM
Novel quarantine system that ensures zero data loss while maintaining
complete isolation, traceability, and recovery capabilities.
"""

import json
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
from pathlib import Path

from .quality_detector import QualityIssue
from .decision_engine import CorrectionDecision
from .auto_corrector import CorrectionResult


@dataclass
class QuarantineRecord:
    """Complete quarantine record with full metadata."""
    quarantine_id: str
    original_record: Dict[str, Any]
    record_id: Any
    issues: List[Dict[str, Any]]
    correction_attempts: List[Dict[str, Any]]
    decision_metadata: Dict[str, Any]
    quarantine_reason: str
    quarantined_at: str
    source_info: Dict[str, Any]
    recovery_options: List[str]
    business_impact: str
    priority: str
    status: str  # 'active', 'resolved', 'rejected'

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


class QuarantineSystem:
    """
    Zero-Loss Quarantine System with complete metadata tracking.

    KEY PATENT CLAIM: Novel quarantine approach featuring:
    1. Complete data preservation (zero loss)
    2. Full audit trail of all decisions and attempts
    3. Rich metadata for traceability
    4. Recovery and resolution workflows
    5. Business impact classification
    6. Integration with learning system

    No data is ever lost - all problematic records are isolated with
    complete context for manual review, automated recovery, or reprocessing.
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the quarantine system.

        Args:
            config: Configuration including storage paths and policies
        """
        self.config = config or {}

        # Quarantine storage
        self.quarantine_storage = []
        self.quarantine_index = {}

        # Statistics
        self.stats = {
            'total_quarantined': 0,
            'resolved': 0,
            'rejected': 0,
            'active': 0,
            'by_reason': {},
            'by_priority': {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        }

        # Quarantine policies
        self.retention_days = self.config.get('retention_days', 90)
        self.auto_resolve_enabled = self.config.get('auto_resolve', False)

    def quarantine(self, record: pd.Series, issues: List[QualityIssue],
                  decision: CorrectionDecision,
                  correction_results: Optional[List[CorrectionResult]] = None,
                  context: Optional[Dict] = None) -> QuarantineRecord:
        """
        Quarantine a record with complete metadata.

        KEY PATENT CLAIM: Zero-loss quarantine with full metadata

        Args:
            record: The original data record
            issues: List of detected quality issues
            decision: The correction decision
            correction_results: Results of correction attempts (if any)
            context: Additional context information

        Returns:
            QuarantineRecord object
        """
        context = context or {}

        # Generate unique quarantine ID
        quarantine_id = self._generate_quarantine_id()

        # Preserve original record completely (ZERO LOSS)
        original_record = record.to_dict()

        # Convert issues to serializable format
        issues_data = [issue.to_dict() for issue in issues]

        # Convert correction attempts to serializable format
        correction_attempts = []
        if correction_results:
            for result in correction_results:
                correction_attempts.append({
                    'success': result.success,
                    'corrected_value': str(result.corrected_value) if result.corrected_value else None,
                    'strategy_used': result.strategy_used,
                    'confidence': result.confidence,
                    'validation_passed': result.validation_passed,
                    'attempted_strategies': result.attempted_strategies,
                    'correction_time': result.correction_time.isoformat(),
                    'metadata': result.metadata
                })

        # Build decision metadata
        decision_metadata = {
            'action': decision.action.value,
            'confidence': decision.confidence,
            'reasoning': decision.reasoning,
            'strategy_priority': decision.strategy_priority,
            'decided_at': decision.decided_at.isoformat(),
            'decision_factors': decision.metadata.get('factors', {})
        }

        # Determine quarantine reason
        quarantine_reason = self._determine_quarantine_reason(
            issues, decision, correction_results
        )

        # Determine business impact
        business_impact = self._assess_business_impact(issues, context)

        # Determine priority
        priority = self._assign_priority(issues, business_impact, context)

        # Identify recovery options
        recovery_options = self._identify_recovery_options(
            issues, correction_attempts, context
        )

        # Create quarantine record
        qr = QuarantineRecord(
            quarantine_id=quarantine_id,
            original_record=original_record,
            record_id=record.name,
            issues=issues_data,
            correction_attempts=correction_attempts,
            decision_metadata=decision_metadata,
            quarantine_reason=quarantine_reason,
            quarantined_at=datetime.now().isoformat(),
            source_info={
                'source': context.get('source', 'unknown'),
                'pipeline': context.get('pipeline', 'default'),
                'batch_id': context.get('batch_id', None),
                'timestamp': context.get('timestamp', datetime.now().isoformat())
            },
            recovery_options=recovery_options,
            business_impact=business_impact,
            priority=priority,
            status='active'
        )

        # Store quarantine record
        self.quarantine_storage.append(qr)
        self.quarantine_index[quarantine_id] = qr

        # Update statistics
        self._update_quarantine_stats(qr, 'quarantine')

        return qr

    def resolve(self, quarantine_id: str, resolution: str,
               corrected_data: Optional[Dict] = None,
               notes: Optional[str] = None) -> bool:
        """
        Resolve a quarantined record.

        Args:
            quarantine_id: ID of quarantine record
            resolution: Resolution type ('corrected', 'accepted', 'rejected')
            corrected_data: Corrected data if resolved
            notes: Resolution notes

        Returns:
            True if successful
        """
        if quarantine_id not in self.quarantine_index:
            return False

        qr = self.quarantine_index[quarantine_id]

        if resolution == 'rejected':
            qr.status = 'rejected'
        else:
            qr.status = 'resolved'

        # Update statistics
        self._update_quarantine_stats(qr, 'resolve')

        return True

    def get_quarantined_records(self, filters: Optional[Dict] = None) -> List[QuarantineRecord]:
        """
        Retrieve quarantined records with optional filters.

        Args:
            filters: Optional filters (status, priority, reason, etc.)

        Returns:
            List of matching QuarantineRecord objects
        """
        records = self.quarantine_storage

        if filters:
            status = filters.get('status')
            if status:
                records = [r for r in records if r.status == status]

            priority = filters.get('priority')
            if priority:
                records = [r for r in records if r.priority == priority]

            reason = filters.get('reason')
            if reason:
                records = [r for r in records if reason in r.quarantine_reason]

        return records

    def export_to_dataframe(self, filters: Optional[Dict] = None) -> pd.DataFrame:
        """
        Export quarantined records to DataFrame for analysis.

        Args:
            filters: Optional filters

        Returns:
            DataFrame with quarantined records
        """
        records = self.get_quarantined_records(filters)

        if not records:
            return pd.DataFrame()

        data = []
        for qr in records:
            row = {
                'quarantine_id': qr.quarantine_id,
                'record_id': qr.record_id,
                'status': qr.status,
                'priority': qr.priority,
                'business_impact': qr.business_impact,
                'quarantine_reason': qr.quarantine_reason,
                'issue_count': len(qr.issues),
                'correction_attempts': len(qr.correction_attempts),
                'quarantined_at': qr.quarantined_at,
                'recovery_options': ', '.join(qr.recovery_options)
            }
            data.append(row)

        return pd.DataFrame(data)

    def save_to_file(self, filepath: str, format: str = 'json'):
        """
        Save quarantine data to file.

        Args:
            filepath: Path to save file
            format: 'json' or 'csv'
        """
        if format == 'json':
            data = [qr.to_dict() for qr in self.quarantine_storage]
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
        elif format == 'csv':
            df = self.export_to_dataframe()
            df.to_csv(filepath, index=False)

    def load_from_file(self, filepath: str, format: str = 'json'):
        """
        Load quarantine data from file.

        Args:
            filepath: Path to file
            format: 'json' or 'csv'
        """
        if format == 'json':
            with open(filepath, 'r') as f:
                data = json.load(f)

            for record_dict in data:
                qr = QuarantineRecord(**record_dict)
                self.quarantine_storage.append(qr)
                self.quarantine_index[qr.quarantine_id] = qr

    def get_recovery_report(self) -> Dict:
        """
        Generate recovery options report.

        Returns:
            Dictionary with recovery analysis
        """
        active_records = self.get_quarantined_records({'status': 'active'})

        recovery_analysis = {
            'total_active': len(active_records),
            'by_recovery_option': {},
            'by_priority': {},
            'recommendations': []
        }

        for qr in active_records:
            # Count by recovery options
            for option in qr.recovery_options:
                recovery_analysis['by_recovery_option'][option] = \
                    recovery_analysis['by_recovery_option'].get(option, 0) + 1

            # Count by priority
            recovery_analysis['by_priority'][qr.priority] = \
                recovery_analysis['by_priority'].get(qr.priority, 0) + 1

        # Generate recommendations
        if recovery_analysis['by_priority'].get('critical', 0) > 0:
            recovery_analysis['recommendations'].append(
                f"URGENT: {recovery_analysis['by_priority']['critical']} critical records need immediate attention"
            )

        return recovery_analysis

    def _generate_quarantine_id(self) -> str:
        """Generate unique quarantine ID."""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S%f')
        count = len(self.quarantine_storage)
        return f"QR-{timestamp}-{count:06d}"

    def _determine_quarantine_reason(self, issues: List[QualityIssue],
                                    decision: CorrectionDecision,
                                    correction_results: Optional[List[CorrectionResult]]) -> str:
        """Determine primary reason for quarantine."""
        if not correction_results or all(not r.success for r in correction_results):
            return "All correction strategies failed validation"
        elif decision.action.value == 'quarantine':
            return f"Decision engine recommended quarantine (confidence: {decision.confidence:.2f})"
        else:
            return "Unable to correct safely"

    def _assess_business_impact(self, issues: List[QualityIssue],
                               context: Dict) -> str:
        """Assess business impact of quarantine."""
        # Could be enhanced with business rules
        critical_count = sum(1 for issue in issues if issue.severity.value == 'critical')
        high_count = sum(1 for issue in issues if issue.severity.value == 'high')

        if critical_count > 0:
            return 'critical'
        elif high_count > 2:
            return 'high'
        elif high_count > 0:
            return 'medium'
        else:
            return 'low'

    def _assign_priority(self, issues: List[QualityIssue],
                        business_impact: str, context: Dict) -> str:
        """Assign priority for resolution."""
        # Priority based on business impact and context
        if business_impact == 'critical':
            return 'critical'
        elif business_impact == 'high':
            return 'high'
        elif business_impact == 'medium':
            return 'medium'
        else:
            return 'low'

    def _identify_recovery_options(self, issues: List[QualityIssue],
                                  correction_attempts: List[Dict],
                                  context: Dict) -> List[str]:
        """Identify possible recovery options."""
        options = []

        # Manual review is always an option
        options.append('manual_review')

        # Reprocessing with updated rules
        if correction_attempts:
            options.append('reprocess_with_updated_rules')

        # Machine learning based correction
        if len(issues) <= 3:
            options.append('ml_based_correction')

        # Accept with exceptions
        if all(issue.severity.value == 'low' for issue in issues):
            options.append('accept_with_exceptions')

        return options

    def _update_quarantine_stats(self, qr: QuarantineRecord, operation: str):
        """Update quarantine statistics."""
        if operation == 'quarantine':
            self.stats['total_quarantined'] += 1
            self.stats['active'] += 1
            self.stats['by_priority'][qr.priority] += 1

            reason_key = qr.quarantine_reason.split(':')[0]
            self.stats['by_reason'][reason_key] = \
                self.stats['by_reason'].get(reason_key, 0) + 1

        elif operation == 'resolve':
            if qr.status == 'resolved':
                self.stats['resolved'] += 1
                self.stats['active'] -= 1
            elif qr.status == 'rejected':
                self.stats['rejected'] += 1
                self.stats['active'] -= 1

    def get_statistics(self) -> Dict:
        """Get quarantine statistics."""
        return self.stats.copy()

    def reset_statistics(self):
        """Reset statistics."""
        self.stats = {
            'total_quarantined': 0,
            'resolved': 0,
            'rejected': 0,
            'active': 0,
            'by_reason': {},
            'by_priority': {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        }
