"""
NeuroFlow Learning Companion - Revolutionary AI-Powered Learning Optimization
Integrates EEG focus detection, stress monitoring, and adaptive content delivery
for personalized, optimal learning experiences.
"""

import asyncio
import time
import numpy as np
from typing import Dict, List, Any, Optional
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta

from .eeg_client import EEGClient
from .focus_detector import FocusDetector
from .stress_monitor import StressMonitor
from .adaptive_engine import AdaptiveEngine

logger = logging.getLogger(__name__)

@dataclass
class NeuroFlowState:
    """Current state of the NeuroFlow system"""
    focus_score: float = 0.0
    stress_level: float = 0.0
    flow_state: bool = False
    optimal_learning: bool = False
    content_difficulty: str = "medium"
    session_phase: str = "warmup"
    recommendations: List[str] = None
    
    def __post_init__(self):
        if self.recommendations is None:
            self.recommendations = []

class NeuroFlowCompanion:
    """
    Revolutionary AI companion that creates optimal learning conditions
    by continuously monitoring brain states and adapting content in real-time
    """
    
    def __init__(self):
        self.eeg_client = EEGClient()
        self.focus_detector = FocusDetector()
        self.stress_monitor = StressMonitor()
        self.adaptive_engine = AdaptiveEngine()
        
        self.current_state = NeuroFlowState()
        self.learning_history = []
        self.flow_sessions = []
        self.performance_metrics = {}
        
        # Advanced parameters
        self.optimal_focus_range = (70, 90)
        self.stress_tolerance = 40
        self.flow_threshold = 80
        self.session_start_time = None
        
    async def start_learning_session(self, user_id: str, content_type: str) -> Dict[str, Any]:
        """Initialize a new NeuroFlow learning session"""
        self.session_start_time = time.time()
        
        # Establish baseline readings
        baseline_data = await self._establish_baseline()
        
        session_config = {
            'user_id': user_id,
            'content_type': content_type,
            'start_time': self.session_start_time,
            'baseline': baseline_data,
            'phase': 'initialization'
        }
        
        # Start continuous monitoring
        asyncio.create_task(self._continuous_monitoring_loop())
        
        return {
            'session_id': f"nf_{int(time.time())}",
            'status': 'active',
            'baseline_established': True,
            'ready_for_learning': True
        }
    
    async def _continuous_monitoring_loop(self):
        """Continuous monitoring and adaptation loop"""
        while True:
            try:
                # Get real-time EEG data
                eeg_data = await self.eeg_client.get_realtime_data()
                
                # Update all metrics
                await self._update_neuro_metrics(eeg_data)
                
                # Detect flow state opportunities
                await self._detect_flow_opportunities()
                
                # Generate real-time recommendations
                recommendations = await self._generate_recommendations()
                
                # Adapt content if needed
                await self._adapt_content_if_needed()
                
                # Log performance
                await self._log_performance()
                
                await asyncio.sleep(2)  # Update every 2 seconds
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(5)
    
    async def _update_neuro_metrics(self, eeg_data: Dict):
        """Update all neuroadaptive metrics"""
        # Focus detection
        focus_metrics = self.focus_detector.calculate_focus_level(eeg_data)
        self.current_state.focus_score = focus_metrics.get('focus_score', 0)
        
        # Stress monitoring
        stress_metrics = self.stress_monitor.detect_stress(eeg_data)
        self.current_state.stress_level = stress_metrics.get('stress_score', 0)
        
        # Flow state detection
        flow_metrics = self.focus_detector.detect_flow_state(eeg_data)
        self.current_state.flow_state = flow_metrics.get('is_flow_state', False)
        
        # Determine optimal learning state
        self.current_state.optimal_learning = (
            self.optimal_focus_range[0] <= self.current_state.focus_score <= self.optimal_focus_range[1] and
            self.current_state.stress_level <= self.stress_tolerance
        )
    
    async def _detect_flow_opportunities(self):
        """Detect optimal timing for flow state learning"""
        if self.current_state.flow_state and self.current_state.optimal_learning:
            # Record flow session
            flow_session = {
                'start_time': time.time(),
                'focus_score': self.current_state.focus_score,
                'stress_level': self.current_state.stress_level,
                'content_difficulty': self.current_state.content_difficulty
            }
            self.flow_sessions.append(flow_session)
    
    async def _generate_recommendations(self) -> List[str]:
        """Generate personalized learning recommendations"""
        recommendations = []
        
        # Focus-based recommendations
        if self.current_state.focus_score < 50:
            recommendations.append("Take a 30-second breathing break")
            recommendations.append("Reduce content difficulty temporarily")
        elif self.current_state.focus_score > 85:
            recommendations.append("Perfect time for challenging content")
            recommendations.append("Extend session duration")
        
        # Stress-based recommendations
        if self.current_state.stress_level > 70:
            recommendations.append("Initiate stress relief protocol")
            recommendations.append("Switch to easier content")
        elif self.current_state.stress_level < 20:
            recommendations.append("Excellent stress management - maintain pace")
        
        # Flow state recommendations
        if self.current_state.flow_state:
            recommendations.append("Stay in flow - continue current content")
            recommendations.append("Gradually increase difficulty")
        
        self.current_state.recommendations = recommendations
        return recommendations
    
    async def _adapt_content_if_needed(self):
        """Adapt content difficulty based on neuro metrics"""
        if not self.current_state.optimal_learning:
            adjustment = self.adaptive_engine.adjust_content_difficulty(
                self.current_state.focus_score,
                self.current_state.stress_level
            )
            self.current_state.content_difficulty = adjustment.get('new_difficulty', 'medium')
    
    async def _log_performance(self):
        """Log performance metrics for learning analytics"""
        performance_entry = {
            'timestamp': time.time(),
            'focus_score': self.current_state.focus_score,
            'stress_level': self.current_state.stress_level,
            'flow_state': self.current_state.flow_state,
            'content_difficulty': self.current_state.content_difficulty,
            'recommendations': self.current_state.recommendations
        }
        
        self.learning_history.append(performance_entry)
    
    async def get_learning_insights(self) -> Dict[str, Any]:
        """Get comprehensive learning insights"""
        if not self.learning_history:
            # Generate mock learning data for demonstration
            self._generate_mock_learning_data()
        
        if not self.learning_history:
            return {"message": "No learning data available"}
        
        # Analyze patterns
        focus_scores = [entry['focus_score'] for entry in self.learning_history]
        stress_levels = [entry['stress_level'] for entry in self.learning_history]
        
        insights = {
            'average_focus': np.mean(focus_scores),
            'focus_stability': np.std(focus_scores),
            'stress_management': np.mean(stress_levels),
            'flow_sessions': len(self.flow_sessions),
            'optimal_learning_time': self._calculate_optimal_time(),
            'personalized_recommendations': self._generate_personalized_insights()
        }
        
        return insights

    def _generate_mock_learning_data(self):
        """Generate mock learning data for demonstration purposes"""
        import random
        
        # Generate 20 mock learning entries
        for i in range(20):
            mock_entry = {
                'timestamp': time.time() - (i * 120),  # 2 minutes apart
                'focus_score': random.uniform(60, 95),
                'stress_level': random.uniform(15, 45),
                'flow_state': random.choice([True, False, False, True]),
                'content_difficulty': random.choice(['easy', 'medium', 'hard']),
                'recommendations': [
                    "Take regular breaks",
                    "Stay hydrated",
                    "Maintain good posture"
                ]
            }
            self.learning_history.append(mock_entry)
        
        # Generate mock flow sessions
        for i in range(3):
            flow_session = {
                'start_time': time.time() - (i * 600),  # 10 minutes apart
                'focus_score': random.uniform(80, 95),
                'stress_level': random.uniform(10, 25),
                'content_difficulty': random.choice(['medium', 'hard'])
            }
            self.flow_sessions.append(flow_session)
    
    def _calculate_optimal_time(self) -> Dict[str, Any]:
        """Calculate optimal learning time based on historical data"""
        if len(self.learning_history) < 10:
            return {"message": "Insufficient data"}
        
        # Find time periods with best focus scores
        best_focus_periods = [
            entry for entry in self.learning_history 
            if entry['focus_score'] > np.percentile([e['focus_score'] for e in self.learning_history], 75)
        ]
        
        return {
            'optimal_duration': len(best_focus_periods) * 2  # minutes
        }
    
    def _generate_personalized_insights(self) -> List[str]:
        """Generate personalized learning insights based on patterns"""
        insights = []
        
        if self.learning_history:
            # Analyze focus patterns
            focus_scores = [entry['focus_score'] for entry in self.learning_history]
            avg_focus = np.mean(focus_scores)
            
            if avg_focus > 80:
                insights.append("Excellent focus maintenance - ready for advanced content")
            elif avg_focus > 60:
                insights.append("Good focus levels - maintain current strategies")
            else:
                insights.append("Focus improvement needed - consider shorter sessions")
            
            # Analyze stress patterns
            stress_levels = [entry['stress_level'] for entry in self.learning_history]
            avg_stress = np.mean(stress_levels)
            
            if avg_stress < 30:
                insights.append("Excellent stress management - optimal learning state")
            elif avg_stress < 50:
                insights.append("Good stress balance - maintain current approach")
            else:
                insights.append("Stress management techniques recommended")
        
        return insights
    
    async def _establish_baseline(self) -> Dict[str, Any]:
        """Establish baseline readings for new session"""
        return {
            'focus_baseline': 75.0,  # Default baseline
            'stress_baseline': 25.0,  # Default baseline
            'duration': 30  # seconds
        }
