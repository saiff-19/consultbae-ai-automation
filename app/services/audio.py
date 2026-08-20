import os
import uuid
import librosa
from pydub import AudioSegment
import numpy as np

UPLOAD_DIR = "audio/uploads"

def ensure_upload_dir():
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

def save_upload_file(upload_file) -> str:
    """Saves the uploaded file to disk with a unique UUID filename."""
    ensure_upload_dir()
    ext = os.path.splitext(upload_file.filename)[1]
    if not ext:
        ext = ".wav"  # Default extension if missing
    unique_name = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)
    
    with open(file_path, "wb") as f:
        f.write(upload_file.file.read())
        
    return file_path

def extract_audio_metadata(file_path: str) -> dict:
    """
    Extracts required audio metadata:
    - Duration
    - Sample rate
    - Bitrate
    - Loudness in dB
    """
    metadata = {
        "duration_seconds": None,
        "sample_rate_khz": None,
        "bitrate_kbps": None,
        "loudness_db": None,
        "quality_score": None
    }
    
    try:
        # Pydub can easily get duration, sample rate, and channels
        audio = AudioSegment.from_file(file_path)
        
        metadata["duration_seconds"] = len(audio) / 1000.0
        metadata["sample_rate_khz"] = audio.frame_rate / 1000.0
        
        # Calculate bitrate (kbps) = (sample_rate * bit_depth * channels) / 1000
        bit_depth = audio.sample_width * 8
        channels = audio.channels
        metadata["bitrate_kbps"] = (audio.frame_rate * bit_depth * channels) / 1000.0
        
        # Loudness estimation using librosa
        # Load audio with librosa for more advanced analysis
        y, sr = librosa.load(file_path, sr=None)
        
        # Root Mean Square (RMS) energy to dB
        rms = librosa.feature.rms(y=y)
        if rms.size > 0:
            loudness = 20 * np.log10(np.mean(rms) + 1e-6)
            metadata["loudness_db"] = float(loudness)
            
        # Quality estimate bonus (rough heuristic: less extreme clipping and acceptable loudness = higher quality)
        if metadata["loudness_db"] > -5 or metadata["loudness_db"] < -60:
            metadata["quality_score"] = 4.0 # Potential clipping or too quiet
        else:
            metadata["quality_score"] = 8.5 # Decent range
            
    except Exception as e:
        print(f"Failed to extract metadata for {file_path}: {e}")
        # Allow the process to return None values if extraction completely fails
        # but we don't crash the server.

    return metadata
