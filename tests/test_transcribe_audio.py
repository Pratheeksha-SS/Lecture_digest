import os
import sys
import os
import sys
import types
import importlib
import tempfile
import unittest


def _reload_module_with_fake_genai(fake_genai_module):
    # Ensure the fake module is in sys.modules before importing
    if 'src.transcribe_audio' in sys.modules:
        del sys.modules['src.transcribe_audio']
    if 'google.generativeai' in sys.modules:
        del sys.modules['google.generativeai']
    if fake_genai_module is not None:
        sys.modules['google.generativeai'] = fake_genai_module
    return importlib.import_module('src.transcribe_audio')


class TestTranscribeAudio(unittest.TestCase):
    def setUp(self):
        # Clear any env vars that may interfere
        os.environ.pop('GEMINI_API_KEY', None)
        os.environ.pop('GOOGLE_API_KEY', None)

    def tearDown(self):
        # Clean up inserted fake module
        sys.modules.pop('google.generativeai', None)
        sys.modules.pop('src.transcribe_audio', None)

    def test_missing_api_key_raises(self):
        # Ensure no API key is set
        os.environ.pop('GEMINI_API_KEY', None)
        os.environ.pop('GOOGLE_API_KEY', None)

        fake = types.ModuleType('google.generativeai')
        # Provide a no-op configure function expected by the module
        fake.configure = lambda api_key=None: None
        mod = _reload_module_with_fake_genai(fake)

        with self.assertRaises(RuntimeError) as cm:
            mod.transcribe_audio('does_not_matter.wav')
        self.assertIn('Gemini API key not found', str(cm.exception))

    def test_package_not_installed_raises(self):
        # Set API key but don't provide the package
        os.environ['GEMINI_API_KEY'] = 'test-key'
        # Ensure package is not present
        fake = None
        mod = _reload_module_with_fake_genai(fake)

        with self.assertRaises(RuntimeError) as cm:
            # create a small temp file path to pass to function
            with tempfile.NamedTemporaryFile(delete=False) as tf:
                path = tf.name
            try:
                mod.transcribe_audio(path)
            finally:
                try:
                    os.remove(path)
                except Exception:
                    pass

        self.assertIn('google.generativeai package is not installed', str(cm.exception))

    def test_audio_transcribe_via_audio_api(self):
        # Set API key and provide fake module with audio.transcribe
        os.environ['GEMINI_API_KEY'] = 'test-key'
        fake = types.ModuleType('google.generativeai')
        # Provide a no-op configure function expected by the module
        fake.configure = lambda api_key=None: None

        class FakeAudio:
            @staticmethod
            def transcribe(file, model=None):
                # Return nested structure to exercise _deep_find_text
                return {'level1': {'level2': 'hello from audio'}}

        fake.audio = FakeAudio()

        mod = _reload_module_with_fake_genai(fake)

        with tempfile.NamedTemporaryFile(delete=False) as tf:
            path = tf.name
            tf.write(b'RIFF....')

        try:
            text = mod.transcribe_audio(path)
            self.assertIn('hello from audio', text)
        finally:
            os.remove(path)

    def test_generative_model_fallback(self):
        # Set API key and provide fake module with GenerativeModel
        os.environ['GEMINI_API_KEY'] = 'test-key'

        fake = types.ModuleType('google.generativeai')
        # Provide a no-op configure function expected by the module
        fake.configure = lambda api_key=None: None

        class FakeResponse:
            def __init__(self, t):
                self.text = t

        class GenerativeModel:
            def __init__(self, name):
                self.name = name

            def generate_content(self, parts):
                # parts will include the prompt; return object with .text
                return FakeResponse('generated transcript from model')

        fake.GenerativeModel = GenerativeModel

        mod = _reload_module_with_fake_genai(fake)

        with tempfile.NamedTemporaryFile(delete=False) as tf:
            path = tf.name
            tf.write(b'RIFF....')

        try:
            text = mod.transcribe_audio(path)
            self.assertIn('generated transcript from model', text)
        finally:
            os.remove(path)


if __name__ == '__main__':
    unittest.main()
