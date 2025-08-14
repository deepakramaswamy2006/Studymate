"""Video service for managing YouTube educational videos."""
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import hashlib
import logging

from ..youtube.youtube_client import YouTubeClient

logger = logging.getLogger(__name__)

class VideoService:
    """Service for managing educational video content."""
    
    def __init__(self, api_key: str, cache_dir: str = "cache"):
        """Initialize video service with YouTube client and caching."""
        self.youtube_client = YouTubeClient(api_key)
        self.cache_dir = cache_dir
        self.cache_duration = timedelta(hours=24)
        
        # Ensure cache directory exists
        os.makedirs(cache_dir, exist_ok=True)
    
    def _get_cache_key(self, query: str, max_results: int) -> str:
        """Generate cache key for search query."""
        key_string = f"{query}_{max_results}"
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _get_cache_path(self, cache_key: str) -> str:
        """Get cache file path for a cache key."""
        return os.path.join(self.cache_dir, f"{cache_key}.json")
    
    def _is_cache_valid(self, cache_path: str) -> bool:
        """Check if cached data is still valid."""
        if not os.path.exists(cache_path):
            return False
        
        file_time = datetime.fromtimestamp(os.path.getmtime(cache_path))
        return datetime.now() - file_time < self.cache_duration
    
    def _load_from_cache(self, cache_key: str) -> Optional[List[Dict[str, Any]]]:
        """Load video data from cache."""
        cache_path = self._get_cache_path(cache_key)
        
        if self._is_cache_valid(cache_path):
            try:
                with open(cache_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load cache: {e}")
        
        return None
    
    def _save_to_cache(self, cache_key: str, videos: List[Dict[str, Any]]) -> None:
        """Save video data to cache."""
        cache_path = self._get_cache_path(cache_key)
        
        try:
            with open(cache_path, 'w') as f:
                json.dump(videos, f, indent=2)
        except Exception as e:
            logger.warning(f"Failed to save cache: {e}")
    
    def get_videos_for_topic(self, topic: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Get educational videos for a specific topic with caching.
        
        Args:
            topic: The topic to search for
            max_results: Maximum number of videos to return
            
        Returns:
            List of video information dictionaries
        """
        cache_key = self._get_cache_key(topic, max_results)
        
        # Try to load from cache first
        cached_videos = self._load_from_cache(cache_key)
        if cached_videos is not None:
            logger.info(f"Loaded videos for '{topic}' from cache")
            return cached_videos
        
        # Search for videos
        videos = self.youtube_client.search_educational_videos(topic, max_results)
        
        # Cache the results
        self._save_to_cache(cache_key, videos)
        
        logger.info(f"Found {len(videos)} videos for topic '{topic}'")
        return videos
    
    def get_videos_for_multiple_topics(self, topics: List[str], max_per_topic: int = 3) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get videos for multiple topics.
        
        Args:
            topics: List of topics to search for
            max_per_topic: Maximum videos per topic
            
        Returns:
            Dictionary mapping topics to their videos
        """
        results = {}
        for topic in topics:
            videos = self.get_videos_for_topic(topic, max_per_topic)
            results[topic] = videos
        return results
    
    def clear_cache(self) -> None:
        """Clear all cached video data."""
        try:
            for filename in os.listdir(self.cache_dir):
                if filename.endswith('.json'):
                    os.remove(os.path.join(self.cache_dir, filename))
            logger.info("Video cache cleared")
        except Exception as e:
            logger.error(f"Failed to clear cache: {e}")
    
    def get_video_stats(self) -> Dict[str, Any]:
        """Get statistics about cached videos."""
        try:
            cache_files = [f for f in os.listdir(self.cache_dir) if f.endswith('.json')]
            total_cached = len(cache_files)
            
            total_videos = 0
            for cache_file in cache_files:
                cache_path = os.path.join(self.cache_dir, cache_file)
                try:
                    with open(cache_path, 'r') as f:
                        videos = json.load(f)
                        total_videos += len(videos)
                except:
                    continue
            
            return {
                'total_cached_topics': total_cached,
                'total_cached_videos': total_videos,
                'cache_dir': self.cache_dir
            }
        except Exception as e:
            logger.error(f"Failed to get video stats: {e}")
            return {'total_cached_topics': 0, 'total_cached_videos': 0, 'cache_dir': self.cache_dir}
