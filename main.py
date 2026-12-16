import os
import base64
import io
from dotenv import load_dotenv
from groq import Groq
import json
import requests
import re
import numpy as np
from fastapi import FastAPI, HTTPException
from PIL import Image

from prompt import generate_lyrics_prompt
from moviepy import AudioFileClip
from video import primary_video_generation

app = FastAPI()
load_dotenv()
# root request
@app.get("/")
def respond():
    return HTTPException(status_code=200, detail="Server Online")
# get the lyrics and other data fron the groq ai api on initialization of the app
@app.get("/generate-video")
def main():
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "user",
                    "content": generate_lyrics_prompt()
                }
            ],
            temperature=0.8,
            max_completion_tokens=10000
        )
        retreived_data = response.choices[0].message.content
        if retreived_data:
            # extract the data
            global song_data
            global song_title
            global song_desc
            global lyrics
            global song_tags
            global song_style
            global image_prompt

            song_data = json.loads(retreived_data)
            song_title = song_data["title"]
            song_desc = song_data["desc"]
            lyrics = song_data["lyrics"]
            song_tags = song_data["tags"]
            song_style = song_data["song style prompt"]
            image_prompt = song_data["image_prompt"]

            # generate the song ( Send to Sunno AI )
            sunno_url = "https://apibox.erweima.ai/api/v1/generate"
            payload = json.dumps({
                "lyrics": lyrics_formatter(lyrics=lyrics),
                "style": song_style,
                "title": song_title,
                "instrumental": False,
                "model": "V6",
                "vocalGender": "f",
                # min value of 0.5 tends to product very good results
                "styleWeight": 0.5,
                "weirdnessConstraint": 0.5,
                "callBackUrl": "https://gallon-skilled-swiftness.ngrok-free.dev/callback",
                "customMode": True,
                "negativeTags": (
                    "Rock, heavy metal, anthem rock, distorted guitars, "
                    "screaming vocals, harsh distortion, "
                    "bombastic production, heavy guitar riffs"
                )
            })
            headers = {
                'Authorization': f'Bearer {os.getenv("SUNO_API_KEY")}',
                'Content-Type': 'application/json'
            }
            # initiate the request
            suno_response = requests.request("POST", url=sunno_url, headers=headers, data=payload)
            if suno_response:
                print(suno_response.json())
                print("Successfully generated the song with Sunno AI and waiting for callback...")
                return HTTPException(status_code=200, detail="Successfully generated the song with Sunno AI and waiting for callback.")
    except Exception as e:
        print("An error occurred: ", e)
        return HTTPException(status_code=500, detail="An error occurred while generating the song.")

# Callback endpoint to receive the generated song data from Sunno AI
@app.post("/callback")
def callback(data: dict):
    if data["code"] == 200:
        try:
            print("Received callback data: ", data)
            callback_data = data.get("data", {})
            callback_type = callback_data.get("callbackType")

            # check if it is a completed song generation callback
            if callback_type != "complete":
                print("Waiting for completed audio. Callback:", callback_type)
                return {"status": "callback received"}
            # Extract the generated song data from the callback
            duration = data["data"]["data"][0]["duration"]
            source_audio_url = data["data"]["data"][0]["audio_url"]
            audio_data = AudioFileClip(source_audio_url)

            # generate the image with cloudflare api
            cloudflare_model = "@cf/black-forest-labs/flux-2-klein-9b"
            cloudflare_api_key = os.getenv("CLOUDFLARE_API_KEY")
            cloudflare_account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")

            cloudflare_url = f"https://api.cloudflare.com/client/v4/accounts/{cloudflare_account_id}/ai/run/{cloudflare_model}"
            headers = { "Authorization": f"Bearer {cloudflare_api_key}" }
            payload = {
                # Later add the image prompt variables instead when switching to paid models
                "prompt": "Create a complete blank white image with only white colour",
                "width": "1920",
                "height": "1080"
            }
            cloudflare_response = requests.post(
                url=cloudflare_url,
                headers=headers,
                files={
                    key: (None, value)
                    for key, value in payload.items()
                },
                timeout=120
            )
            if cloudflare_response.status_code == 200:
                # Successfully generated the image with Cloudflare AI
                # print(cloudflare_response.json())
                image_data = cloudflare_response.json()
                image_base64 = image_data["result"]["image"]
                image_bytes = base64.b64decode(image_base64)
                with Image.open(io.BytesIO(image_bytes)) as image:
                    image_background = np.asarray(image.convert("RGB"))

                # create the video
                is_successfull = primary_video_generation(
                    lyrics=lyrics, 
                    duration=duration, 
                    width=1920,
                    height=1080, 
                    fps=24, 
                    image_background=image_background, 
                    audio_clip=audio_data, 
                    title=song_title,
                    song_desc=song_desc,
                    song_tags=song_tags
                )
                if is_successfull == True:
                    return HTTPException(status_code=200, detail="Successfully generated the song and video.")
                else:
                    return HTTPException(status_code=500, detail="An error occurred in youtube upload")
            else:
                print("Failed to generate the image with Cloudflare AI. Status Code:", cloudflare_response.status_code)
                print("Response:", cloudflare_response.json())
                return HTTPException(status_code=500, detail="Failed to generate the image with Cloudflare AI.")
        except Exception as e:
            print("An error occurred while processing the callback data: ", e)
            return HTTPException(status_code=500, detail="An error occurred while processing the callback data.")
    else:
        print("Error in callback endpoint: ", data)
        return HTTPException(status_code=400, detail="Invalid callback data.")

# convert json lyrics to a format that can be used by the Suno AI API
def lyrics_formatter(lyrics: list):
    lyrics_list = []
    for lyricObj in lyrics:
        lyricLine = (
            f"[{float(lyricObj['starting_duration'])}] "
            f"{lyricObj['text']} "
            f"[{float(lyricObj['ending_duration'])}]"
        )
        lyrics_list.append(lyricLine)
    return "\n".join(lyrics_list)

def sanitize_filename(title):
    if not title:
        return "YURIA lyrics video"

    safe_title = re.sub(r'[<>:"/\\|?*\x00-\x1F]', "_", str(title)).strip(" .")
    if not safe_title:
        return "YURIA lyrics video"

    return safe_title