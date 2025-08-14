import random
import time
from datetime import datetime, timedelta
from analytics.learning_insights import LearningInsights

class SimulatedNeuroadaptive:
    """Simulates realistic neuroadaptive data for testing and demonstration"""
    
    def __init__(self):
        self.learning_insights = LearningInsights()
        self.is_session_active = False
        self.current_session = None
        
    def start_simulated_session(self, topic="General Study", duration_minutes=30):
        """Start a simulated neuroadaptive learning session"""
        self.is_session_active = True
        self.current_session = {
            "topic": topic,
            "start_time": datetime.now(),
            "duration": duration_minutes,
            "data_points": []
        }
        
        # Generate realistic baseline values
        self.baseline_focus = random.uniform(70, 85)
        self.baseline_stress = random.uniform(20, 40)
        
        return {
            "session_id": f"sim_{int(time.time())}",
            "status": "active",
            "topic": topic,
            "estimated_duration": duration_minutes
        }
    
    def get_real_time_metrics(self):
        """Get current simulated neuroadaptive metrics"""
        if not self.is_session_active:
            return None
            
        # Simulate realistic fluctuations
        focus_score = max(0, min(100, self.baseline_focus + random.uniform(-15, 10)))
        stress_level = max(0, min(100, self.baseline_stress + random.uniform(-10, 15)))
        engagement = max(0, min(100, focus_score - stress_level * 0.3 + random.uniform(-5, 5)))
        
        # Add some realistic patterns
        time_elapsed = (datetime.now() - self.current_session["start_time"]).seconds / 60
        
        # Simulate fatigue over time
        if time_elapsed > 20:
            focus_score *= (1 - (time_elapsed - 20) * 0.01)
        
        # Simulate stress spikes during difficult content
        if random.random() < 0.1:
            stress_level += random.uniform(10, 25)
        
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "focus_score": round(focus_score, 1),
            "stress_level": round(stress_level, 1),
            "engagement_level": round(engagement, 1),
            "attention_index": round(focus_score * 0.7 + engagement * 0.3, 1),
            "cognitive_load": round(stress_level * 0.6 + (100 - focus_score) * 0.4, 1),
            "optimal_learning_state": focus_score > 75 and stress_level < 40
        }
        
        self.current_session["data_points"].append(metrics)
        return metrics
    
    def end_simulated_session(self):
        """End the current simulated session and save data"""
        if not self.is_session_active:
            return None
            
        self.is_session_active = False
        
        # Calculate session summary
        data_points = self.current_session["data_points"]
        if data_points:
            avg_focus = sum(d["focus_score"] for d in data_points) / len(data_points)
            avg_stress = sum(d["stress_level"] for d in data_points) / len(data_points)
            avg_engagement = sum(d["engagement_level"] for d in data_points) / len(data_points)
            
            # Determine optimal learning time
            optimal_periods = [d for d in data_points if d["optimal_learning_state"]]
            optimal_duration = len(optimal_periods) * 2  # Approximate minutes
            
            session_data = {
                "duration": int((datetime.now() - self.current_session["start_time"]).seconds / 60),
                "focus_score": round(avg_focus, 1),
                "stress_level": round(avg_stress, 1),
                "engagement_level": round(avg_engagement, 1),
                "topic": self.current_session["topic"],
                "optimal_learning_time": optimal_duration
            }
            
            # Save to learning insights
            self.learning_insights.record_study_session(session_data)
            
            return {
                "session_summary": session_data,
                "insights": self.learning_insights.get_insights()
            }
        
        return None
    
    def generate_demo_data(self, days=7):
        """Generate realistic demo data for the past N days"""
        topics = ["Machine Learning", "Python Programming", "Data Structures", "Neural Networks", "Statistics"]
        
        for day in range(days):
            date = datetime.now() - timedelta(days=day)
            
            # Generate 1-3 sessions per day
            num_sessions = random.randint(1, 3)
            
            for session_num in range(num_sessions):
                session_data = {
                    "start_time": date.replace(hour=random.randint(9, 20), minute=random.randint(0, 59)),
                    "duration": random.randint(15, 90),
                    "topic": random.choice(topics),
                    "focus_score": random.uniform(60, 95),
                    "stress_level": random.uniform(15, 55),
                    "engagement_level": random.uniform(70, 95)
                }
                
                self.learning_insights.record_study_session(session_data)
        
        return self.learning_insights.get_insights()

# Real-time dashboard integration
class RealTimeDashboard:
    """Provides real-time simulated data for Streamlit dashboard"""
    
    def __init__(self):
        self.simulator = SimulatedNeuroadaptive()
        
    def get_live_metrics(self):
        """Get current live metrics for display"""
        if self.simulator.is_session_active:
            return self.simulator.get_real_time_metrics()
        return None
    
    def start_session(self, topic="Study Session", duration=30):
        """Start a new learning session"""
        return self.simulator.start_simulated_session(topic, duration)
    
    def end_session(self):
        """End current session and get summary"""
        return self.simulator.end_simulated_session()
    
    def get_learning_insights(self):
        """Get comprehensive learning insights"""
        return self.simulator.learning_insights.get_insights()

# Quick test function
def test_real_time_system():
    """Test the real-time simulated system"""
    dashboard = RealTimeDashboard()
    
    print("🧠 Testing Real-Time Neuroadaptive System")
    print("=" * 50)
    
    # Generate demo data
    insights = dashboard.simulator.generate_demo_data(days=3)
    print(f"✅ Generated {insights['total_sessions']} demo sessions")
    
    # Start a live session
    session = dashboard.start_session("Python Programming", 30)
    print(f"🚀 Started session: {session['topic']}")
    
    # Simulate real-time data
    print("\n📊 Real-time metrics:")
    for i in range(5):
        metrics = dashboard.get_live_metrics()
        if metrics:
            print(f"  Focus: {metrics['focus_score']}% | Stress: {metrics['stress_level']}% | Engagement: {metrics['engagement_level']}%")
        time.sleep(0.5)
    
    # End session and get insights
    summary = dashboard.end_session()
    if summary:
        print(f"\n📈 Session Summary:")
        print(f"  Duration: {summary['session_summary']['duration']} min")
        print(f"  Avg Focus: {summary['session_summary']['focus_score']}%")
        print(f"  Learning Streak: {summary['insights']['learning_streak']} days")
    
    return dashboard

if __name__ == "__main__":
    test_real_time_system()
