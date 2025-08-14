"""Advanced Focus Level Detection using EEG Data"""
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class FocusDetector:
    """Advanced focus level detection using multiple EEG metrics"""
    
    def __init__(self, window_size: int = 60):
        self.window_size = window_size
        self.focus_history = []
        self.baseline_established = False
        self.baseline_metrics = {}
        
    def calculate_focus_level(self, eeg_data: Dict) -> Dict[str, float]:
        """Calculate comprehensive focus level from EEG data"""
        metrics = {}
        
        # Extract band powers
        bands = eeg_data.get('band_powers', {})
        alpha = bands.get('alpha', 0)
        beta = bands.get('beta', 0)
        theta = bands.get('theta', 0)
        gamma = bands.get('gamma', 0)
        
        # Primary focus indicators
        metrics['beta_alpha_ratio'] = beta / alpha if alpha > 0 else 0
        metrics['theta_beta_ratio'] = theta / beta if beta > 0 else 0
        metrics['gamma_alpha_ratio'] = gamma / alpha if alpha > 0 else 0
        
        # Advanced metrics
        metrics['engagement_index'] = beta / (alpha + theta) if (alpha + theta) > 0 else 0
        metrics['cognitive_load'] = (beta + gamma) / (alpha + theta) if (alpha + theta) > 0 else 0
        
        # Overall focus score (0-100)
        focus_score = self._calculate_composite_focus(metrics)
        metrics['focus_score'] = focus_score
        
        return metrics
        
    def _calculate_composite_focus(self, metrics: Dict) -> float:
        """Calculate composite focus score from multiple metrics"""
        # Weighted combination of different indicators
        weights = {
            'beta_alpha_ratio': 0.3,
            'engagement_index': 0.4,
            'cognitive_load': 0.2,
            'theta_beta_ratio': 0.1
        }
        
        score = 0
        for metric, weight in weights.items():
            if metric in metrics:
                # Normalize each metric to 0-100 scale
                normalized = self._normalize_metric(metrics[metric], metric)
                score += normalized * weight
                
        return max(0, min(100, score))
        
    def _normalize_metric(self, value: float, metric_type: str) -> float:
        """Normalize individual metrics to 0-100 scale"""
        # Define normalization ranges based on empirical data
        ranges = {
            'beta_alpha_ratio': (0.5, 3.0),
            'engagement_index': (0.3, 2.0),
            'cognitive_load': (0.5, 4.0),
            'theta_beta_ratio': (0.2, 1.5)
        }
        
        min_val, max_val = ranges.get(metric_type, (0, 1))
        normalized = ((value - min_val) / (max_val - min_val)) * 100
        return max(0, min(100, normalized))
        
    def detect_flow_state(self, metrics: Dict) -> Dict[str, bool]:
        """Detect if user is in flow state"""
        flow_indicators = {
            'high_beta': metrics.get('beta', 0) > 40,
            'moderate_alpha': 30 <= metrics.get('alpha', 0) <= 60,
            'low_theta': metrics.get('theta', 0) < 20,
            'stable_gamma': 10 <= metrics.get('gamma', 0) <= 25
        }
        
        # Flow state requires 3+ indicators
        flow_score = sum(flow_indicators.values())
        is_flow = flow_score >= 3
        
        return {
            'is_flow_state': is_flow,
            'flow_score': flow_score,
            'indicators': flow_indicators
        }
        
    def get_focus_trend(self) -> Dict[str, float]:
        """Analyze focus trend over time"""
        if len(self.focus_history) < 5:
            return {'trend': 0, 'volatility': 0}
            
        recent = self.focus_history[-10:] if len(self.focus_history) >= 10 else self.focus_history
        trend = np.polyfit(range(len(recent)), recent, 1)[0]
        volatility = np.std(recent)
        
        return {
            'trend': trend,
            'volatility': volatility,
            'average_focus': np.mean(recent),
            'focus_stability': 100 - (volatility * 10)
        }
        
    def establish_baseline(self, baseline_data: List[Dict]):
        """Establish baseline metrics for individual user"""
        if len(baseline_data) < 30:
            logger.warning("Insufficient data for baseline establishment")
            return
            
        # Calculate average metrics during baseline period
        alpha_values = [d.get('alpha', 0) for d in baseline_data]
        beta_values = [d.get('beta', 0) for d in baseline_data]
        theta_values = [d.get('theta', 0) for d in baseline_data]
        
        self.baseline_metrics = {
            'alpha_baseline': np.mean(alpha_values),
            'beta_baseline': np.mean(beta_values),
            'theta_baseline': np.mean(theta_values),
            'alpha_std': np.std(alpha_values),
            'beta_std': np.std(beta_values),
            'theta_std': np.std(theta_values)
        }
        
        self.baseline_established = True
        
    def get_personalized_focus_score(self, current_metrics: Dict) -> float:
        """Calculate focus score relative to user's baseline"""
        if not self.baseline_established:
            return self.calculate_focus_level(current_metrics).get('focus_score', 50)
            
        # Compare current metrics to baseline
        alpha = current_metrics.get('alpha', 0)
        beta = current_metrics.get('beta', 0)
        
        alpha_z = (alpha - self.baseline_metrics['alpha_baseline']) / self.baseline_metrics['alpha_std']
        beta_z = (beta - self.baseline_metrics['beta_baseline']) / self.baseline_metrics['beta_std']
        
        # Personalized focus score
        personalized_score = 50 + (beta_z * 10) - (abs(alpha_z) * 5)
        return max(0, min(100, personalized_score))
