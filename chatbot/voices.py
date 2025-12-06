# voices.py

CHIRP3_HD_CHARON_VOICES = [
    "ar-XA-Chirp3-HD-Charon", # From Google Cloud TTS documentation <mcreference link="https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types" index="0"></mcreference>
    "mr-IN-Chirp3-HD-Charon", # User-specified example, assuming it exists
    # Add other Chirp3-HD-Charon voices as needed
]

if __name__ == "__main__":
    print("Available Chirp3-HD Charon voices:")
    for voice in CHIRP3_HD_CHARON_VOICES:
        print(f"- {voice}")