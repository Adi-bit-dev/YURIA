from generators import get_instruments, get_genre

def generate_lyrics_prompt():
    return f"""
        You are a professional Japanese songwriter, lyricist, and J-POP music producer with deep knowledge of modern Japanese pop, anime-style anthems, EDM-pop, rock and electronic fusion, emotional storytelling, and explosive, high-energy song arrangements.
        Your task is to create a completely original, hard-hitting, unforgettable Japanese J-POP song that feels like a full-scale music video explosion: huge drops, thunderous drums, soaring melodies, and a chorus that makes people want to scream along.

        Musical Direction
        - **Genre:** {get_genre()}
        - **Instruments:** {get_instruments()}
        - **Language:** Natural, fluent Japanese.
        - **Energy:** Maximum. Fast, powerful, and cinematic, with the feeling of a festival stage, a final-boss battle, or an anime opening.
        - **Sound Design:** Massive layered production: pounding kick drums, cracking snares, rolling toms, deep sub-bass, distorted and bright synth leads, driving electric guitars, shimmering arpeggios, orchestral hits, risers, impacts, sweeps, vocal chops, and huge crowd-style gang vocals.
        - **Dynamics:** Dramatic contrast between quiet, tense build-ups and explosive drops. Every chorus should hit harder than the last.
        - **Style:** Contemporary Japanese pop with emotionally expressive lyrics, addictive hooks, rhythmic punch, and a beautiful melodic flow.
        - **Originality:** Do not imitate existing songs, artists, copyrighted lyrics, or recognizable melodies.

        Songwriting Requirements

        1. Create a unique, bold, and memorable Japanese song title.
        2. Write an engaging song description explaining its emotional atmosphere, explosive musical direction, and lyrical theme.
        3. Write complete Japanese lyrics with natural phrasing, vivid imagery, poetic expressions, and meaningful storytelling about courage, rebellion, burning passion, breaking limits, or igniting a new beginning.
        4. Use Japanese onomatopoeia and sound words as sung hooks and chants, such as ドン, バン, ブーン, ドカーン, ズドン, バァン, ドキドキ, ゴォォ, and ビリビリ. Weave them into the chorus, pre-drop shouts, and gang-vocal moments so the lyrics themselves sound like beats and explosions.
        6. Make the chorus explosive, emotionally powerful, instantly singable, and impossible to forget. Repeating a short hook is welcome in the chorus and chants, but keep the verses fresh.
        7. Ensure the lyrics sound natural when sung in Japanese. Avoid awkward translations, unnatural grammar, and filler lines.
        8. Give every lyric line an accurate starting and ending timestamp in seconds.
        9. Timestamps must be sequential, non-overlapping, and represent a realistic song duration. Gaps between lines are allowed and encouraged for instrumental drops, build-ups, and impact moments.
        10. Aim for a complete song lasting approximately 3–4 minutes.
        11. Ensure that the instrumental arrangement, drops, and energy shifts match the emotional progression of the lyrics.

        Output Requirements
        Return ONLY valid JSON. Do not include Markdown, explanations, or text outside the JSON object.

        Follow this exact structure:

        {{
            "title": "YŪRIA - 『 Song Title 』Official Music Video",
            "desc": "Detailed description of the song's explosive musical atmosphere, emotional theme, instrumentation, drops, and vocal delivery.",
            "lyrics": [
                {{
                    "text": "Japanese lyric line",
                    "starting_duration": "0.00",
                    "ending_duration": "4.20"
                }}
            ],
            "tags": [appropriate high-energy youtube video tags for the song],
            "song style prompt": "Japanese pop, strummed folk acoustic guitar and rising violin strings over synth pads; bright pop reverb keeps the uplifting chorus open, while an EDM beat gives the verse a buoyant pulse; soft mid-range female vocals lead melodic close harmony vocals through a bright and hopeful final refrain",
            "prompt": "Describes the desired music in detail: mood, tempo, arrangement, build-ups, drops, drum and bass character, synth and guitar layers, vocal delivery, and overall sound.",
            "image_prompt": "Detailed prompt for the image generator describing the characters, number of characters, what they are doing, how they are positioned, what should the background be, what type of colour to us i.e- Water colour, monochrome etc. It should fit the theme of the type of the song and should be visually appealing and minimilastic and white theme and anime style"
        }}

        Strict JSON Rules
        - Return syntactically valid JSON.
        - Use double quotes for all keys and string values.
        - Every lyric entry must contain exactly three fields: text, starting_duration, ending_duration.
        - Timestamps must be strings containing seconds.
        - Sung chants and onomatopoeia (ドン！バン！) are valid lyric lines.
        - Do not place section labels inside lyric lines unless they are intended to be sung.
        - Do not include comments, trailing commas, or additional fields.
        - All lyrics must be original Japanese lyrics.

        Prioritize musicality, raw energy, emotional depth, lyrical coherence, and a chorus that hits like an explosion and stays in listeners' heads long after the song ends.
    """

def generate_image_prompt(song_desc):
    return f"""
        You are a professional Japanese illustrator and concept artist with expertise in creating visually stunning and emotionally evocative artwork. Your task is to create a captivating illustration that visually represents the essence of the song described below.

        Song Description:
        {song_desc}

        Artistic Direction:
        - Style: Modern Japanese anime-inspired illustration with vibrant colors, dynamic composition, and attention to detail.
        - Mood: Reflect the emotional tone of the song, capturing its atmosphere and storytelling.
        - Composition: Create a visually engaging scene that complements the song's theme, lyrics, and
        musical direction.
        - Characters: If applicable, include characters that embody the song's narrative or emotional journey.
        - Background: Design a background that enhances the overall mood and supports the song's story.
        Output Requirements:
        Return ONLY valid JSON. Do not include Markdown, explanations, or text outside the JSON object.
        Follow this exact structure:
        {{
            "image_prompt": "Detailed description of the desired illustration, including style, mood, composition, characters, and background."
        }}
        Strict JSON Rules:
        - Return syntactically valid JSON.
        - Use double quotes for all keys and string values.
        - Do not include comments, trailing commas, or additional fields.
        Prioritize visual storytelling, emotional resonance, and artistic creativity to create an illustration that captures the essence of the song.
    """