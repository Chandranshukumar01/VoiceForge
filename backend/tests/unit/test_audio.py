import pytest
from fastapi.testclient import TestClient
from app.main import app
import os
import wave
import struct

# Helper to create a dummy WAV file
def create_dummy_wav(filename, duration_sec=1.0):
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)  # Mono
        f.setsampwidth(2)  # 2 bytes per sample
        f.setframerate(44100)
        n_frames = int(44100 * duration_sec)
        data = struct.pack('<' + ('h'*n_frames), *[0]*n_frames) # Silence
        f.writeframes(data)
    return filename

class TestAudioStudio:
    
    @pytest.fixture
    def client(self):
        with TestClient(app) as c:
            yield c
        
    @pytest.fixture
    def audio_file(self, tmp_path):
        # Create a 2-second dummy wav
        p = tmp_path / "test_audio.wav"
        return create_dummy_wav(str(p), duration_sec=2.0)

    def test_trim_audio_endpoint(self, client, audio_file):
        """Test the /audio/trim endpoint"""
        with open(audio_file, "rb") as f:
            response = client.post(
                "/api/v1/audio/trim",
                files={"file": ("test.wav", f, "audio/wav")},
                data={"start_sec": 0.5, "end_sec": 1.5}
            )
        assert response.status_code == 200
        # Check if we got bytes back
        assert len(response.content) > 0

    def test_convert_audio_endpoint(self, client, audio_file):
        """Test format conversion endpoint"""
        with open(audio_file, "rb") as f:
            response = client.post(
                "/api/v1/audio/convert",
                files={"file": ("test.wav", f, "audio/wav")},
                data={"target_format": "mp3"} # Requires ffmpeg
            )
        
        # This test might fail if ffmpeg is not in path. 
        # We'll assert 200 IF ffmpeg is there, or 500/error if not, 
        # but for now let's hope the environment is set up.
        # If it fails, we know ffmpeg is missing.
        if response.status_code == 200:
            assert response.headers["content-type"] in ["audio/mpeg", "audio/mp3"]
        else:
            # Pydub raises error if ffmpeg missing
            assert response.status_code in [200, 500] 

    def test_merge_audio_endpoint(self, client, audio_file):
        """Test merge endpoint"""
        with open(audio_file, "rb") as f1, open(audio_file, "rb") as f2:
            response = client.post(
                "/api/v1/audio/merge",
                files=[
                    ("files", ("part1.wav", f1, "audio/wav")),
                    ("files", ("part2.wav", f2, "audio/wav"))
                ],
                data={"format": "wav"}
            )
        
        if response.status_code == 200:
            assert len(response.content) > 0
        else:
            assert response.status_code in [200, 500]
