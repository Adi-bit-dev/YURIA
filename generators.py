import random

def get_instruments():
    instruments = [
        "Piano", "Acoustic Guitar", "Electric Guitar",
        "Bass Guitar", "Drum Kit", "Electronic Drums",
        "Synthesizer", "Digital Keyboard", "Violin",
        "Cello", "Viola", "Double Bass", "Flute",
        "Saxophone", "Trumpet", "Trombone", "Clarinet",
        "Harp", "Ukulele", "Electric Piano", "Organ",
        "Accordion", "Marimba", "Xylophone", "Harmonica"
    ]

    item_count = random.randint(3, len(instruments))
    selected_instruments = random.sample(instruments, item_count)
    return selected_instruments

def get_genre():
    genres = [    
        "J-POP", "Pop", "Soft Rock"
        "Indie Pop", "Indie Rock", "R&B", "Hip-Hop", "Jazz",
        "Blues", "Electronic Dance Music (EDM)",
        "Synthwave", "Lo-fi", "Classical", "Folk", "Acoustic Pop"
    ]
    item_count = random.randint(2, len(genres))
    selected_genres = random.sample(genres, item_count)
    return selected_genres