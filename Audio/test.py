from pydub import AudioSegment

# Load MP3 file
audio = AudioSegment.from_mp3("./data/CalarNunca008.mp3")

# Export as WAV
audio.export("./data/CalarNunca008.wav", format="wav")