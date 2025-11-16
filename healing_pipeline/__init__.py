"""
Self-Healing Data Pipeline
A patent-pending intelligent data quality and auto-correction system.
"""

__version__ = "1.0.0"
__author__ = "Self-Healing Pipeline Project"

from healing_pipeline.core.quality_detector import QualityDetector
from healing_pipeline.core.decision_engine import AdaptiveDecisionEngine
from healing_pipeline.core.auto_corrector import HierarchicalAutoCorrector
from healing_pipeline.core.quarantine_system import QuarantineSystem
from healing_pipeline.core.learning_system import LearningSystem
from healing_pipeline.core.pipeline_orchestrator import PipelineOrchestrator

__all__ = [
    'QualityDetector',
    'AdaptiveDecisionEngine',
    'HierarchicalAutoCorrector',
    'QuarantineSystem',
    'LearningSystem',
    'PipelineOrchestrator',
]
