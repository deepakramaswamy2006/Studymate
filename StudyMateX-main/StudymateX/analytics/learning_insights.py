import json
import os
from datetime import datetime, timedelta
import pandas as pd

class LearningInsights:
    def __init__(self, data_path="StudymateX/data/learning_data.json"):
        self.data_path = data_path
        self.data = self.load_data()
    
    def load_data(self):
        """Load existing learning data"""
        if os.path.exists(self.data_path):
            with open(self.data_path, 'r') as f:
                return json.load(f)
        return {
            "study_sessions": [],
            "user_progress": {
                "total_study_time": 0,
                "focus_score_avg": 0,
                "stress_level_avg": 0,
                "completed_topics": [],
                "learning_streak": 0
            },
            "daily_analytics": [],
            "neuroadaptive_data": []
        }
    
    def save_data(self):
        """Save learning data to file"""
        os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
        with open(self.data_path, 'w') as f:
            json.dump(self.data, f, indent=2, default=str)
    
    def record_study_session(self, session_data):
        """Record a study session with neuroadaptive data"""
        session = {
            "session_id": len(self.data["study_sessions"]) + 1,
            "start_time": session_data.get("start_time", datetime.now().isoformat()),
            "end_time": session_data.get("end_time", datetime.now().isoformat()),
            "duration_minutes": session_data.get("duration", 0),
            "topic": session_data.get("topic", "general"),
            "focus_score": session_data.get("focus_score", 0),
            "stress_level": session_data.get("stress_level", 0),
            "engagement_level": session_data.get("engagement_level", 0),
            "materials_studied": session_data.get("materials", [])
        }
        
        self.data["study_sessions"].append(session)
        self.update_user_progress()
        self.save_data()
    
    def update_user_progress(self):
        """Update overall user progress metrics"""
        sessions = self.data["study_sessions"]
        if not sessions:
            return
        
        total_time = sum(s.get("duration_minutes", 0) for s in sessions)
        focus_scores = [s.get("focus_score", 0) for s in sessions if s.get("focus_score", 0) > 0]
        stress_levels = [s.get("stress_level", 0) for s in sessions if s.get("stress_level", 0) > 0]
        
        self.data["user_progress"]["total_study_time"] = total_time
        self.data["user_progress"]["focus_score_avg"] = sum(focus_scores) / len(focus_scores) if focus_scores else 0
        self.data["user_progress"]["stress_level_avg"] = sum(stress_levels) / len(stress_levels) if stress_levels else 0
        
        # Calculate learning streak
        self.data["user_progress"]["learning_streak"] = self.calculate_streak()
    
    def calculate_streak(self):
        """Calculate consecutive days of studying"""
        if not self.data["study_sessions"]:
            return 0
        
        sessions = sorted(self.data["study_sessions"], key=lambda x: x["start_time"])
        streak = 0
        current_date = datetime.now().date()
        
        for session in reversed(sessions):
            session_date = datetime.fromisoformat(session["start_time"]).date()
            if session_date == current_date or session_date == current_date - timedelta(days=streak):
                streak += 1
            else:
                break
        
        return streak
    
    def get_insights(self):
        """Generate learning insights"""
        sessions = self.data["study_sessions"]
        if not sessions:
            return {
                "message": "No learning data available. Start studying to see insights!",
                "recommendations": [
                    "Begin a study session to start collecting data",
                    "Connect neuroadaptive devices for enhanced insights",
                    "Try different study materials to track progress"
                ]
            }
        
        insights = {
            "total_sessions": len(sessions),
            "total_study_time": self.data["user_progress"]["total_study_time"],
            "average_focus_score": round(self.data["user_progress"]["focus_score_avg"], 2),
            "average_stress_level": round(self.data["user_progress"]["stress_level_avg"], 2),
            "learning_streak": self.data["user_progress"]["learning_streak"],
            "recent_sessions": sessions[-5:] if len(sessions) > 5 else sessions,
            "recommendations": self.generate_recommendations()
        }
        
        return insights
    
    def generate_recommendations(self):
        """Generate personalized recommendations based on data"""
        sessions = self.data["study_sessions"]
        if not sessions:
            return []
        
        recommendations = []
        
        # Focus recommendations
        avg_focus = self.data["user_progress"]["focus_score_avg"]
        if avg_focus < 70:
            recommendations.append("Try shorter study sessions with more breaks")
            recommendations.append("Use neuroadaptive feedback to optimize focus")
        
        # Stress management
        avg_stress = self.data["user_progress"]["stress_level_avg"]
        if avg_stress > 50:
            recommendations.append("Incorporate stress-reduction techniques during study")
            recommendations.append("Consider adjusting study environment based on stress patterns")
        
        # Learning streak
        streak = self.data["user_progress"]["learning_streak"]
        if streak < 3:
            recommendations.append("Aim for daily study sessions to build consistency")
        
        return recommendations
    
    def get_daily_summary(self, date=None):
        """Get summary for a specific day"""
        if date is None:
            date = datetime.now().date()
        
        sessions = [s for s in self.data["study_sessions"] 
                   if datetime.fromisoformat(s["start_time"]).date() == date]
        
        if not sessions:
            return {"message": f"No study sessions on {date}"}
        
        return {
            "date": str(date),
            "sessions_count": len(sessions),
            "total_time": sum(s["duration_minutes"] for s in sessions),
            "average_focus": sum(s["focus_score"] for s in sessions) / len(sessions),
            "topics": list(set(s["topic"] for s in sessions))
        }

# Usage example for integration
def initialize_learning_analytics():
    """Initialize the learning analytics system"""
    li = LearningInsights()
    return li

# Quick test function
def test_learning_system():
    """Test the learning analytics system"""
    li = LearningInsights()
    
    # Add sample data
    sample_session = {
        "duration": 30,
        "focus_score": 85,
        "stress_level": 25,
        "topic": "Machine Learning Basics",
        "materials": ["PDF Chapter 1", "Video Lecture"]
    }
    
    li.record_study_session(sample_session)
    insights = li.get_insights()
    
    print("Learning Analytics System Test:")
    print(f"Total Sessions: {insights['total_sessions']}")
    print(f"Total Study Time: {insights['total_study_time']} minutes")
    print(f"Average Focus: {insights['average_focus_score']}%")
    print("Recommendations:")
    for rec in insights['recommendations']:
        print(f"  • {rec}")

if __name__ == "__main__":
    test_learning_system()
