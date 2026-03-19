import sys
sys.path.insert(0, 'src')
from audio_cleaner import clean_audio
import tempfile
import os

print('Testing audio_cleaner...')
with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as f:
    f.write(b'dummy audio data')
    temp_path = f.name

try:
    cleaned = clean_audio(temp_path)
    print('Cleaned path:', cleaned)
except Exception as e:
    print('Error:', e)
finally:
    os.remove(temp_path)
