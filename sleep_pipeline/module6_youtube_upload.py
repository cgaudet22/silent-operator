"""
Module 6: YouTube Upload
Uploads video to YouTube.
"""
from pathlib import Path
from typing import Dict
import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from config import YOUTUBE_CLIENT_SECRETS

SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

class YouTubeUploader:
    def __init__(self):
        self.credentials_path = Path(YOUTUBE_CLIENT_SECRETS)
        self.credentials = self._get_credentials()
        self.youtube = build('youtube', 'v3', credentials=self.credentials)
    
    def _get_credentials(self):
        """Get or refresh YouTube credentials."""
        creds = None
        token_path = Path('youtube_token.json')
        
        if token_path.exists():
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not self.credentials_path.exists():
                    raise FileNotFoundError(f"YouTube credentials not found: {self.credentials_path}")
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_path), SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open(token_path, 'w') as token:
                token.write(creds.to_json())
        
        return creds
    
    def upload_video(self, video_path: Path, metadata: Dict):
        """Upload video to YouTube."""
        body = {
            'snippet': {
                'title': metadata['title'],
                'description': metadata['description'],
                'tags': metadata.get('tags', []),
                'categoryId': '27'  # Education
            },
            'status': {
                'privacyStatus': metadata.get('privacy', 'public')
            }
        }
        
        media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True)
        
        request = self.youtube.videos().insert(
            part=','.join(body.keys()),
            body=body,
            media_body=media
        )
        
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"Upload progress: {int(status.progress() * 100)}%")
        
        print(f"Video uploaded: https://www.youtube.com/watch?v={response['id']}")
        return response
