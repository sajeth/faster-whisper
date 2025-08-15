#!/usr/bin/env python3

from faster_whisper import WhisperModel

# Test with small model on CPU
model = WhisperModel("tiny", device="cpu", compute_type="int8")

# Use existing test audio file
audio_file = "tests/data/jfk.flac"

print(f"Transcribing {audio_file}...")
segments, info = model.transcribe(audio_file, beam_size=5)

print(f"Detected language: {info.language} (probability: {info.language_probability:.2f})")
print("\nTranscription:")
for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")