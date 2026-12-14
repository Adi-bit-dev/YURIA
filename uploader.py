import os
import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors
from googleapiclient.http import MediaFileUpload

# Scope required for uploading videos
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

# Credentials
client_id = os.getenv("GOOGLE_CLIENT_ID")
client_secret = os.getenv("GOOGLE_CLIENT_SECERET")

def get_authenticated_service():
    """Authenticate via OAuth 2.0 using Client ID and Client Secret without a JSON file."""
    client_config = {
        "installed": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": ["http://localhost"],
        }
    }

    flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_config(
        client_config, SCOPES
    )
    # Opens a local browser window for OAuth login on first run
    credentials = flow.run_local_server(port=0)
    return googleapiclient.discovery.build("youtube", "v3", credentials=credentials)


def upload_video(
    youtube,
    file_path: str,
    title: str,
    description: str,
    tags: list[str] | None = None,
    category_id: str = "22",
    privacy_status: str = "private"
):
    """Upload a video file to YouTube using a resumable upload."""
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags or ["python", "youtube-api", "upload"],
            "categoryId": category_id,  # "22" = People & Blogs
        },
        "status": {
            "privacyStatus": privacy_status,  # "private", "unlisted", or "public"
        },
    }

    # Set chunksize (e.g., 1024 * 1024 for 1 MB chunks) for large files
    media = MediaFileUpload(file_path, chunksize=1024 * 1024, resumable=True)

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    print("Starting upload...")
    response = None
    try:
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"Uploaded {int(status.progress() * 100)}%")
    except googleapiclient.errors.HttpError as e:
        print(f"An HTTP error {e.resp.status} occurred:\n{e.content}")
        return None

    video_id = response.get("id")
    print(f"Upload complete! Video ID: {video_id}")
    print(f"Watch URL: https://www.youtube.com/watch?v={video_id}")
    return video_id


# if __name__ == "__main__":
#     # Allow http://localhost redirect during local OAuth testing
#     os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

#     client_id = os.environ.get("YT_CLIENT_ID", "YOUR_CLIENT_ID")
#     client_secret = os.environ.get("YT_CLIENT_SECRET", "YOUR_CLIENT_SECRET")

#     if client_id == "YOUR_CLIENT_ID" or client_secret == "YOUR_CLIENT_SECRET":
#         raise ValueError(
#             "Please set YT_CLIENT_ID and YT_CLIENT_SECRET environment variables "
#             "or replace the placeholder strings before running."
#         )

#     youtube_service = get_authenticated_service(client_id, client_secret)

#     upload_video(
#         youtube=youtube_service,
#         file_path="my_video.mp4",
#         title="My Python Uploaded Video",
#         description="Uploaded using the YouTube Data API v3 in Python.",
#         tags=["python", "automation", "youtube"],
#         category_id="22",
#         privacy_status="private",
#     )