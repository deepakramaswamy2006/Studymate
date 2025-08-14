"""YouTube API client for searching educational videos."""
import os
from typing import List, Dict, Any
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import logging

logger = logging.getLogger(__name__)

class YouTubeClient:
    """Client for interacting with YouTube Data API v3."""
    
    def __init__(self, api_key: str):
        """Initialize YouTube client with API key."""
        self.api_key = api_key
        self.youtube = build('youtube', 'v3', developerKey=api_key)
    
    def search_educational_videos(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for educational videos related to a topic.
        
        Args:
            query: Search query/topic
            max_results: Maximum number of results to return
            
        Returns:
            List of video information dictionaries
        """
        try:
            search_response = self.youtube.search().list(
                q=f"{query} educational tutorial",
                type='video',
                part='id,snippet',
                maxResults=max_results,
                order='relevance',
                videoDuration='medium',  # 4-20 minutes
                relevanceLanguage='en'
            ).execute()
            
            videos = []
            for item in search_response['items']:
                video_id = item['id']['videoId']
                snippet = item['snippet']
                
                # Get additional video details
                video_details = self.youtube.videos().list(
                    part='statistics,contentDetails',
                    id=video_id
                ).execute()
                
                if video_details['items']:
                    video_info = video_details['items'][0]
                    videos.append({
                        'video_id': video_id,
                        'title': snippet['title'],
                        'description': snippet['description'],
                        'thumbnail': snippet['thumbnails']['high']['url'],
                        'channel_title': snippet['channelTitle'],
                        'published_at': snippet['publishedAt'],
                        'duration': video_info['contentDetails']['duration'],
                        'view_count': int(video_info['statistics'].get('viewCount', 0)),
                        'like_count': int(video_info['statistics'].get('likeCount', 0)),
                        'url': f"https://www.youtube.com/watch?v={video_id}"
                    })
            
            return videos
            
        except HttpError as e:
            logger.error(f"YouTube API error: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error searching videos: {e}")
            return []
    
    def search_videos_by_topics(self, topics: List[str], max_per_topic: int = 3) -> Dict[str, List[Dict[str, Any]]]:
        """
        Search for videos across multiple topics.
        
        Args:
            topics: List of topic strings
            max_per_topic: Maximum videos per topic
            
        Returns:
            Dictionary mapping topics to video lists
        """
        results = {}
        for topic in topics:
            videos = self.search_educational_videos(topic, max_per_topic)
            results[topic] = videos
        return results
