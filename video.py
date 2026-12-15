import numpy as np
import proglog
import re
from moviepy import (
    ImageClip,
    TextClip,
    CompositeVideoClip,
    vfx
)
import tempfile
import os
from uploader import upload_video, get_authenticated_service

def center_position(clip, offset_y=0, width=1920, height=1080):
    """
    Position a TextClip so the visible glyphs (not the clip's padded box) are
    exactly at the center of the frame. `offset_y` shifts it down (+) or up (-).

    A plain with_position("center") centers the whole text box, but that box
    has extra space above the characters, so the text ends up slightly low.
    """
    alpha = clip.mask.get_frame(0) > 0.5          # True where text is drawn
    ys, xs = np.where(alpha)
    ink_cx = (xs.min() + xs.max()) / 2
    ink_cy = (ys.min() + ys.max()) / 2
    return (round(width / 2 - ink_cx), round(height / 2 - ink_cy + offset_y))

def sanitize_filename(title):
    if not title:
        return "YURIA lyrics video"

    safe_title = re.sub(r'[<>:"/\\|?*\x00-\x1F]', "_", str(title)).strip(" .")
    if not safe_title:
        return "YURIA lyrics video"

    return safe_title
    
def primary_video_generation(lyrics, duration, width = 1920, height = 1080, fps = 24, image_background=None, audio_clip=None, title = "YURIA Lyrics Video", song_desc="", song_tags = []):
    # Fonts used for this video generation.
    JP_FONT = "fonts/Noto_Sans_JP/static/NotoSansJP-Medium.ttf"
    EN_FONT = "fonts/Inter/static/Inter_18pt-Regular.ttf"

    # Extra transparent padding around every text clip.
    # TextClip crops tightly to the font's metrics, which cuts off the bottom of
    # kana / descenders and the stroke. (horizontal, vertical) in pixels.
    TEXT_MARGIN = (40, 40)

    # Set to True to also show the English line under the Japanese one
    SHOW_ENGLISH = False
    FADE_IN_DURATION = 0.5
    FADE_OUT_DURATION = 0.5

    # Background image
    background_image = (
        ImageClip(image_background)
        .resized((width, height))
        .with_duration(duration)
    )

    lyric_clips = []
    for lineObj in lyrics:
        start = float(lineObj["starting_duration"])
        end = float(lineObj["ending_duration"])

        text_duration = end - start

        # Japanese subtitle - centered on the frame (horizontally and vertically)
        japanese_lyric = TextClip(
            font=JP_FONT,
            text=lineObj["text"],
            font_size=90,
            color="black",
            stroke_color="black",
            stroke_width=1,
            margin=TEXT_MARGIN,          # <-- fixes the cut-off text
            text_align="center",
        )
        japanese_lyric = (
            japanese_lyric
            .with_duration(text_duration)
            .with_start(start)
            .with_effects([
                vfx.CrossFadeIn(FADE_IN_DURATION),
                vfx.CrossFadeOut(FADE_OUT_DURATION)
            ])
            .with_position(center_position(japanese_lyric, width=width, height=height))   # <-- true center
        )
        lyric_clips.append(japanese_lyric)

        # English translation (optional) - placed just below the Japanese line
        if SHOW_ENGLISH:
            english_lyric = TextClip(
                font=EN_FONT,
                text=lineObj["english_translation"],
                font_size=60,
                color="black",
                stroke_color="black",
                stroke_width=1,
                margin=TEXT_MARGIN,
                text_align="center",
            )
            english_lyric = (
                english_lyric
                .with_duration(text_duration)
                .with_start(start)
                .with_effects([
                    vfx.CrossFadeIn(FADE_IN_DURATION),
                    vfx.CrossFadeOut(FADE_OUT_DURATION)
                ])
                .with_position(center_position(english_lyric, offset_y=70, width=width, height=height))
            )
            lyric_clips.append(english_lyric)

    # Combine everything
    final_video = CompositeVideoClip(
        [background_image, *lyric_clips],
        size=(width, height)
    )
    # Add the audio
    final_video = final_video.with_audio(audio_clip)
    # Quick preview window (needs pygame):
    # final_video.preview(fps=fps)

    # Render to a file
    global output_path
    with tempfile.TemporaryDirectory() as temp_dir:
        output_filename = f"{sanitize_filename(title)}.mp4"
        output_path = os.path.join(temp_dir, output_filename)
        progress_logger = proglog.TqdmProgressBarLogger(
            notebook="default",
            print_messages=True
        )
        final_video.write_videofile(
            output_path,
            fps=fps,
            codec="libx264",
            audio=True,
            logger=progress_logger
        )
        print("YURIA lyrics video generated successfully!")
        # authenticate with youtube api
        youtube = get_authenticated_service()
        # upload the generated video
        video_id = upload_video(
            youtube=youtube,
            file_path=output_path,
            title=title,
            description=song_desc,
            tags=song_tags,
            category_id="10",  # Music
            privacy_status="private"
        )
        if video_id:
            print(f"Successfully uploaded: https://www.youtube.com/watch?v={video_id}")
            return True
        else:
            return