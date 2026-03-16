'''
Connector: Python and Azure Video Indexer
'''
import os
import time
import json
import logging
import requests
import yt_dlp
from azure.identity import DefaultAzureCredential

logger = logging.getLogger('Video-Indexer')


class VideoIndexerService:
    def __init__(self):
        self.account_id = os.getenv('AZURE_VI_ACCOUNT_ID')
        self.location = os.getenv('AZURE_VI_LOCATION')
        self.subscription_id = os.getenv('AZURE_VI_SUBSCRIPTION_ID')
        self.resource_group = os.getenv('AZURE_RESOURCE_GROUP')
        self.vi_name = os.getenv('AZURE_VI_NAME', 'videocomplianceproject')
        self.credential = DefaultAzureCredential()

    def get_access_token(self):
        '''
        Generates an ARM Access token
        '''
        try:
            token_object = self.credential.get_token('https://management.azure.com/.default')
            return token_object.token
        except Exception as e:
            logger.error(f'Failed to get Azure token: {e}')
            raise

    def get_account_token(self, arm_access_token):
        '''
        Exchanges ARM Token for Video Indexer Account token
        '''
        url = (
            f'https://management.azure.com/subscriptions/{self.subscription_id}'
            f'/resourceGroups/{self.resource_group}'
            f'/providers/Microsoft.VideoIndexer/accounts/{self.vi_name}'
            f'/generateAccessToken?api-version=2024-01-01'
        )
        headers = {'Authorization': f'Bearer {arm_access_token}'}
        payload = {'permissionType': 'Contributor', 'scope': 'Account'}

        response = requests.post(url, headers=headers, json=payload)
        if response.status_code != 200:
            raise Exception(f'Failed to get VI Token : {response.text}')

        return response.json().get('accessToken')

    def download_youtube_video(self, video_url: str, output_path: str = "temp_audit_video.mp4") -> str:
        """
        Download a YouTube video locally and return the downloaded file path.
        """
        logger.info(f"Downloading the Youtube Video : {video_url}")

        try:
            ydl_opts = {
                "format": "18/best",
                "outtmpl": output_path,
                "noplaylist": True,
                "quiet": False,
                "extractor_args": {
                    "youtube": {
                        "player_client": ["default"]
                    }
                }
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([video_url])

            if not os.path.exists(output_path):
                raise Exception(f"Downloaded file not found at path: {output_path}")

            logger.info(f"Download completed: {output_path}")
            return output_path

        except Exception as e:
            raise Exception(f"Youtube video downloading failed : {str(e)}")

    def upload_video(self, video_path, video_name):
        arm_token = self.get_access_token()
        vi_token = self.get_account_token(arm_token)
        api_url = f'https://api.videoindexer.ai/{self.location}/Accounts/{self.account_id}/Videos'

        params = {
            'accessToken': vi_token,
            'name': video_name,
            'privacy': 'Private',
            'indexingPreset': 'Default'
        }

        logger.info(f'Uploading file {video_path} to Azure')

        with open(video_path, 'rb') as video_file:
            files = {'file': video_file}
            response = requests.post(api_url, params=params, files=files)

        if response.status_code != 200:
            raise Exception(f'Azure Upload Failed : {response.text}')

        data = response.json()
        video_id = data.get('id')
        if not video_id:
            raise Exception(f'Azure upload succeeded but no video id returned: {data}')

        return video_id

    def wait_for_processing(self, video_id):
        logger.info(f'Waiting for the video {video_id} to process')

        while True:
            arm_token = self.get_access_token()
            vi_token = self.get_account_token(arm_token)

            url = f'https://api.videoindexer.ai/{self.location}/Accounts/{self.account_id}/Videos/{video_id}/Index'
            params = {'accessToken': vi_token}

            response = requests.get(url, params=params)
            if response.status_code != 200:
                raise Exception(f'Failed to fetch video indexing result : {response.text}')

            data = response.json()
            state = data.get('state')

            if state == 'Processed':
                with open("debug_vi_index.json", "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                logger.info("Saved Azure Video Indexer response to debug_vi_index.json")
                return data
            elif state == 'Failed':
                raise Exception('Video Indexing Failed in Azure')
            elif state == 'Quarantined':
                raise Exception('Video Quarantined (Copyright/Content Policy Violation)')

            logger.info(f'Status : {state}. Waiting for 30s')
            time.sleep(30)

    def extract_data(self, vi_json):
        '''
        Parses the Azure Video Indexer JSON into workflow state format
        '''
        transcript_lines = []
        ocr_lines = []

        videos = vi_json.get('videos', [])
        for v in videos:
            insights = v.get('insights', {})

            # Transcript
            for item in insights.get('transcript', []):
                text = item.get('text')
                if text:
                    transcript_lines.append(text)

            # OCR
            for item in insights.get('ocr', []):
                text = item.get('text')
                if text:
                    ocr_lines.append(text)

        transcript_text = ' '.join(transcript_lines)

        logger.info(f"Transcript segments found: {len(transcript_lines)}")
        logger.info(f"OCR segments found: {len(ocr_lines)}")
        logger.info(f"Transcript length: {len(transcript_text)}")

        return {
            'transcript': transcript_text,
            'ocr_text': ocr_lines,
            'video_metadata': {
                'duration': vi_json.get('summarizedInsights', {}).get('duration'),
                'platform': 'youtube'
            }
        }