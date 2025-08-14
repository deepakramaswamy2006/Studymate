"""Stress Detection and Management System"""
import asyncio
from typing import Dict, List, Any
import logging
import time

logger = logging.getLogger(__name__)

class StressMonitor:
    """Comprehensive stress detection and management system"""
    
    def __init__(self):
        self.stress_history = []
        self.breathing_exercises = []
        self.stress_threshold = 70
        self.critical_stress_threshold = 85
        
    def detect_stress(self, eeg_data: Dict) -> Dict[str, Any]:
        """Detect stress levels from EEG data"""
        stress_indicators = {}
        
        # Primary stress indicators from EEG
        bands = eeg_data.get('band_powers', {})
        gamma = bands.get('gamma', 0)
        theta = bands.get('theta', 0)
        alpha = bands.get('alpha', 0)
        
        # Stress indicators
        stress_indicators['gamma_theta_ratio'] = gamma / theta if theta > 0 else 0
        stress_indicators['alpha_suppression'] = alpha < 30  # Low alpha indicates stress
        stress_indicators['high_frequency_activity'] = gamma > 50
        
        # Composite stress score
        stress_score = self._calculate_stress_score(stress_indicators)
        stress_indicators['stress_score'] = stress_score
        
        # Determine stress level
        stress_level = self._determine_stress_level(stress_score)
        stress_indicators['stress_level'] = stress_level
        
        # Store in history
        self.stress_history.append({
            'timestamp': time.time(),
            'stress_score': stress_score,
            'indicators': stress_indicators
        })
        
        return stress_indicators
        
    def _calculate_stress_score(self, indicators: Dict) -> float:
        """Calculate composite stress score"""
        score = 0
        
        # Gamma/theta ratio (higher = more stress)
        gamma_theta = indicators.get('gamma_theta_ratio', 0)
        if gamma_theta > 3:
            score += 40
        elif gamma_theta > 2:
            score += 25
        elif gamma_theta > 1:
            score += 10
            
        # Alpha suppression
        if indicators.get('alpha_suppression', False):
            score += 30
            
        # High frequency activity
        if indicators.get('high_frequency_activity', False):
            score += 30
            
        return min(100, score)
        
    def _determine_stress_level(self, stress_score: float) -> str:
        """Determine stress level category"""
        if stress_score >= self.critical_stress_threshold:
            return 'critical'
        elif stress_score >= self.stress_threshold:
            return 'high'
        elif stress_score >= 50:
            return 'moderate'
        else:
            return 'low'
            
    def get_stress_recommendations(self, stress_level: str) -> Dict[str, Any]:
        """Get stress management recommendations"""
        recommendations = {
            'immediate_actions': [],
            'breathing_exercise': None,
            'break_duration': 0,
            'content_adjustment': None
        }
        
        if stress_level == 'critical':
            recommendations['immediate_actions'] = [
                'Stop current session',
                'Take deep breathing',
                'Consider physical movement',
                'Hydrate'
            ]
            recommendations['breathing_exercise'] = self._get_breathing_exercise('emergency')
            recommendations['break_duration'] = 300  # 5 minutes
            recommendations['content_adjustment'] = 'pause_session'
            
        elif stress_level == 'high':
            recommendations['immediate_actions'] = [
                'Take breathing break',
                'Reduce content difficulty',
                'Short break recommended'
            ]
            recommendations['breathing_exercise'] = self._get_breathing_exercise('stress_relief')
            recommendations['break_duration'] = 180  # 3 minutes
            recommendations['content_adjustment'] = 'simplify'
            
        elif stress_level == 'moderate':
            recommendations['immediate_actions'] = [
                'Brief breathing exercise',
                'Continue with awareness'
            ]
            recommendations['breathing_exercise'] = self._get_breathing_exercise('quick')
            recommendations['break_duration'] = 60  # 1 minute
            recommendations['content_adjustment'] = 'maintain'
            
        else:
            recommendations['immediate_actions'] = ['Continue learning']
            recommendations['content_adjustment'] = 'maintain'
            
        return recommendations
        
    def _get_breathing_exercise(self, type: str) -> Dict[str, Any]:
        """Get appropriate breathing exercise"""
        exercises = {
            'emergency': {
                'name': '4-7-8 Emergency Breathing',
                'instructions': [
                    'Inhale through nose for 4 counts',
                    'Hold breath for 7 counts',
                    'Exhale through mouth for 8 counts',
                    'Repeat 3-4 times'
                ],
                'duration': 60
            },
            'stress_relief': {
                'name': 'Box Breathing',
                'instructions': [
                    'Inhale for 4 counts',
                    'Hold for 4 counts',
                    'Exhale for 4 counts',
                    'Hold empty for 4 counts',
                    'Repeat 4-6 cycles'
                ],
                'duration': 120
            },
            'quick': {
                'name': 'Quick Reset',
                'instructions': [
                    'Take 3 deep breaths',
                    'Inhale slowly through nose',
                    'Exhale slowly through mouth',
                    'Focus on breathing'
                ],
                'duration': 30
            }
        }
        
        return exercises.get(type, exercises['quick'])
        
    def get_stress_trend(self) -> Dict[str, Any]:
        """Analyze stress trends over time"""
        if len(self.stress_history) < 5:
            return {'message': 'Insufficient data for trend analysis'}
            
        recent_stress = [s['stress_score'] for s in self.stress_history[-10:]]
        
        trend = {
            'average_stress': np.mean(recent_stress),
            'max_stress': np.max(recent_stress),
            'min_stress': np.min(recent_stress),
            'stress_volatility': np.std(recent_stress),
            'stress_episodes': len([s for s in recent_stress if s > self.stress_threshold])
        }
        
        # Determine if stress is increasing or decreasing
        if len(recent_stress) >= 5:
            slope = np.polyfit(range(len(recent_stress)), recent_stress, 1)[0]
            trend['stress_direction'] = 'increasing' if slope > 0 else 'decreasing'
            trend['trend_strength'] = abs(slope)
            
        return trend
        
    def get_stress_management_plan(self) -> Dict[str, Any]:
        """Generate comprehensive stress management plan"""
        trend = self.get_stress_trend()
        
        plan = {
            'current_status': trend,
            'daily_recommendations': [],
            'weekly_goals': [],
            'long_term_strategies': []
        }
        
        if trend.get('average_stress', 0) > 50:
            plan['daily_recommendations'] = [
                'Start sessions with 2-minute breathing exercise',
                'Take breaks every 15 minutes',
                'Monitor stress levels continuously',
                'End sessions with relaxation'
            ]
            
            plan['weekly_goals'] = [
                'Reduce average stress by 10%',
                'Increase break frequency',
                'Practice stress management techniques daily'
            ]
            
            plan['long_term_strategies'] = [
                'Establish consistent sleep schedule',
                'Regular physical exercise',
                'Mindfulness meditation practice',
                'Optimize study environment'
            ]
            
        return plan
        
    def trigger_emergency_protocol(self) -> Dict[str, Any]:
        """Trigger emergency protocol for critical stress"""
        return {
            'action': 'emergency_stress_protocol',
            'immediate_steps': [
                'Stop all content delivery',
                'Initiate emergency breathing',
                'Contact support if needed',
                'Log stress incident'
            ],
            'follow_up': [
                'Review stress triggers',
                'Adjust learning plan',
                'Consider professional help if persistent'
            ]
        }
