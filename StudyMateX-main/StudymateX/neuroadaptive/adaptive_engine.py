"""Adaptive Content Engine based on EEG Focus Detection"""
import asyncio
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class AdaptiveEngine:
    """Engine for dynamically adjusting content based on EEG focus levels"""
    
    def __init__(self):
        self.difficulty_levels = ['easy', 'medium', 'hard', 'expert']
        self.current_difficulty = 'medium'
        self.focus_thresholds = {
            'low_focus': 30,
            'medium_focus': 60,
            'high_focus': 80
        }
        self.adaptation_history = []
        
    def adjust_content_difficulty(self, focus_score: float, stress_level: float) -> Dict[str, Any]:
        """Adjust content difficulty based on focus and stress levels"""
        adjustments = {}
        
        # Primary difficulty adjustment based on focus
        if focus_score >= self.focus_thresholds['high_focus']:
            new_difficulty = self._increase_difficulty()
            adjustments['difficulty_change'] = 'increased'
            adjustments['new_difficulty'] = new_difficulty
            adjustments['reason'] = 'high_focus_detected'
            
        elif focus_score <= self.focus_thresholds['low_focus']:
            new_difficulty = self._decrease_difficulty()
            adjustments['difficulty_change'] = 'decreased'
            adjustments['new_difficulty'] = new_difficulty
            adjustments['reason'] = 'low_focus_detected'
            
        else:
            adjustments['difficulty_change'] = 'maintained'
            adjustments['new_difficulty'] = self.current_difficulty
            adjustments['reason'] = 'optimal_focus'
            
        # Stress-based adjustments
        if stress_level > 70:
            adjustments['stress_intervention'] = True
            adjustments['suggested_break'] = True
            adjustments['breathing_exercise'] = True
            
        # Store adaptation for learning
        self.adaptation_history.append({
            'timestamp': asyncio.get_event_loop().time(),
            'focus_score': focus_score,
            'stress_level': stress_level,
            'adjustments': adjustments
        })
        
        return adjustments
        
    def _increase_difficulty(self) -> str:
        """Increase content difficulty"""
        current_index = self.difficulty_levels.index(self.current_difficulty)
        if current_index < len(self.difficulty_levels) - 1:
            self.current_difficulty = self.difficulty_levels[current_index + 1]
        return self.current_difficulty
        
    def _decrease_difficulty(self) -> str:
        """Decrease content difficulty"""
        current_index = self.difficulty_levels.index(self.current_difficulty)
        if current_index > 0:
            self.current_difficulty = self.difficulty_levels[current_index - 1]
        return self.current_difficulty
        
    def get_learning_recommendations(self, focus_trend: Dict) -> Dict[str, Any]:
        """Generate personalized learning recommendations"""
        recommendations = {}
        
        # Analyze focus patterns
        if focus_trend.get('volatility', 0) > 30:
            recommendations['session_type'] = 'micro_learning'
            recommendations['duration'] = '5-10 minutes'
            recommendations['break_frequency'] = 'every 2 minutes'
            
        elif focus_trend.get('average_focus', 0) > 70:
            recommendations['session_type'] = 'deep_learning'
            recommendations['duration'] = '30-45 minutes'
            recommendations['break_frequency'] = 'every 15 minutes'
            
        else:
            recommendations['session_type'] = 'moderate_learning'
            recommendations['duration'] = '15-20 minutes'
            recommendations['break_frequency'] = 'every 10 minutes'
            
        # Content recommendations based on focus stability
        stability = focus_trend.get('focus_stability', 50)
        if stability > 80:
            recommendations['content_type'] = 'complex_problems'
            recommendations['interaction_mode'] = 'interactive'
        elif stability > 60:
            recommendations['content_type'] = 'guided_examples'
            recommendations['interaction_mode'] = 'mixed'
        else:
            recommendations['content_type'] = 'simple_concepts'
            recommendations['interaction_mode'] = 'passive'
            
        return recommendations
        
    def detect_flow_state_opportunities(self, eeg_data: Dict) -> Dict[str, Any]:
        """Detect optimal timing for flow state learning"""
        opportunities = {
            'flow_state_ready': False,
            'optimal_duration': 0,
            'content_suggestions': []
        }
        
        focus_score = eeg_data.get('focus_score', 0)
        stress_level = eeg_data.get('stress_level', 0)
        
        # Check for flow state conditions
        if focus_score >= 80 and stress_level <= 30:
            opportunities['flow_state_ready'] = True
            opportunities['optimal_duration'] = 25  # minutes
            opportunities['content_suggestions'] = [
                'challenging_problems',
                'creative_exercises',
                'synthesis_tasks'
            ]
            
        elif focus_score >= 70 and stress_level <= 40:
            opportunities['flow_state_ready'] = True
            opportunities['optimal_duration'] = 20
            opportunities['content_suggestions'] = [
                'complex_reading',
                'analytical_tasks',
                'problem_solving'
            ]
            
        return opportunities
        
    def get_adaptation_report(self) -> Dict[str, Any]:
        """Generate comprehensive adaptation report"""
        if not self.adaptation_history:
            return {'message': 'No adaptation data available'}
            
        recent_adaptations = self.adaptation_history[-10:]
        
        report = {
            'total_adaptations': len(self.adaptation_history),
            'recent_adjustments': recent_adaptations,
            'difficulty_progression': self._analyze_difficulty_progression(),
            'focus_improvement': self._calculate_focus_improvement(),
            'optimal_learning_times': self._find_optimal_times()
        }
        
        return report
        
    def _analyze_difficulty_progression(self) -> Dict[str, Any]:
        """Analyze how difficulty has progressed"""
        if len(self.adaptation_history) < 5:
            return {'message': 'Insufficient data'}
            
        difficulties = [adj['adjustments'].get('new_difficulty', 'medium') 
                       for adj in self.adaptation_history[-10:]]
        
        progression = {
            'current_difficulty': self.current_difficulty,
            'difficulty_changes': len([d for d in difficulties if d != self.current_difficulty]),
            'improvement_trend': self._calculate_improvement_trend(difficulties)
        }
        
        return progression
        
    def _calculate_focus_improvement(self) -> float:
        """Calculate overall focus improvement over time"""
        if len(self.adaptation_history) < 10:
            return 0
            
        recent_focus = [adj.get('focus_score', 50) for adj in self.adaptation_history[-10:]]
        older_focus = [adj.get('focus_score', 50) for adj in self.adaptation_history[-20:-10]]
        
        if len(older_focus) == 0:
            return 0
            
        improvement = np.mean(recent_focus) - np.mean(older_focus)
        return improvement
        
    def _find_optimal_times(self) -> List[str]:
        """Find optimal learning times based on historical data"""
        # This would analyze patterns in adaptation history
        # For now, return general recommendations
        return ['9:00-11:00 AM', '2:00-4:00 PM', '7:00-9:00 PM']
