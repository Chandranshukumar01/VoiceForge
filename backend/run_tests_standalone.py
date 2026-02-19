"""
Standalone test runner to bypass conftest.py issues.
"""
import sys
import unittest.mock as mock
import importlib.machinery

def create_module(name):
    """Create a mock module with proper ModuleSpec for torch._dynamo compatibility"""
    mod = mock.MagicMock()
    mod.__name__ = name
    mod.__path__ = []
    mod.__spec__ = importlib.machinery.ModuleSpec(name, None, origin=None)
    mod.__loader__ = None
    mod.__file__ = f"<mocked_{name}>"
    return mod

# Mock ALL problematic modules BEFORE any imports with proper ModuleSpec
sys.modules['pydub'] = create_module('pydub')
sys.modules['pydub.AudioSegment'] = create_module('pydub.AudioSegment')
sys.modules['pydub.utils'] = create_module('pydub.utils')
sys.modules['pyaudioop'] = create_module('pyaudioop')
sys.modules['cv2'] = create_module('cv2')
sys.modules['mediapipe'] = create_module('mediapipe')

# Properly mock torch with ALL submodules
torch_mock = create_module('torch')
sys.modules['torch'] = torch_mock
sys.modules['torch.nn'] = create_module('torch.nn')
sys.modules['torch.nn.functional'] = create_module('torch.nn.functional')
sys.modules['torch.optim'] = create_module('torch.optim')
sys.modules['torch.utils'] = create_module('torch.utils')
sys.modules['torchvision'] = create_module('torchvision')
sys.modules['transformers'] = create_module('transformers')
sys.modules['whisper'] = create_module('whisper')
sys.modules['faster_whisper'] = create_module('faster_whisper')
sys.modules['edge_tts'] = create_module('edge_tts')
sys.modules['sentence_transformers'] = create_module('sentence_transformers')
sys.modules['ollama'] = create_module('ollama')
sys.modules['coqui_tts'] = create_module('coqui_tts')
sys.modules['kokoro'] = create_module('kokoro')
sys.modules['pyannote_audio'] = create_module('pyannote_audio')
sys.modules['demucs'] = create_module('demucs')
sys.modules['noisereduce'] = create_module('noisereduce')
sys.modules['speechbrain'] = create_module('speechbrain')
sys.modules['presidio_analyzer'] = create_module('presidio_analyzer')
sys.modules['presidio_anonymizer'] = create_module('presidio_anonymizer')
sys.modules['opentelemetry'] = create_module('opentelemetry')
sys.modules['opentelemetry.trace'] = create_module('opentelemetry.trace')
sys.modules['opentelemetry.sdk'] = create_module('opentelemetry.sdk')
sys.modules['opentelemetry.sdk.trace'] = create_module('opentelemetry.sdk.trace')
sys.modules['opentelemetry.sdk.trace.export'] = create_module('opentelemetry.sdk.trace.export')
sys.modules['opentelemetry.exporter'] = create_module('opentelemetry.exporter')
sys.modules['opentelemetry.exporter.otlp'] = create_module('opentelemetry.exporter.otlp')
sys.modules['nltk'] = create_module('nltk')
sys.modules['scipy'] = create_module('scipy')
sys.modules['scipy.stats'] = create_module('scipy.stats')
sys.modules['sklearn'] = create_module('sklearn')

sys.path.insert(0, '.')
sys.path.insert(0, './tests')

import unittest

# Import test modules
from tests.unit import (
    test_core_optimizer,
    test_core_pipeline,
    test_core_cache,
    test_core_tracing,
    test_core_speculative,
    test_core_websocket,
    test_core_model_cascade,
    test_services_batching
)

# Build test suite
loader = unittest.TestLoader()
suite = unittest.TestSuite()

suite.addTests(loader.loadTestsFromModule(test_core_optimizer))
suite.addTests(loader.loadTestsFromModule(test_core_pipeline))
suite.addTests(loader.loadTestsFromModule(test_core_cache))
suite.addTests(loader.loadTestsFromModule(test_core_tracing))
suite.addTests(loader.loadTestsFromModule(test_core_speculative))
suite.addTests(loader.loadTestsFromModule(test_core_websocket))
suite.addTests(loader.loadTestsFromModule(test_core_model_cascade))
suite.addTests(loader.loadTestsFromModule(test_services_batching))

# Run tests
runner = unittest.TextTestRunner(verbosity=2)
result = runner.run(suite)

# Summary
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print(f"Tests run: {result.testsRun}")
print(f"Failures: {len(result.failures)}")
print(f"Errors: {len(result.errors)}")

if result.failures:
    print("\nFAILURES:")
    for test, trace in result.failures:
        print(f"  - {test}")
        
if result.errors:
    print("\nERRORS:")
    for test, trace in result.errors:
        print(f"  - {test}")

if result.wasSuccessful():
    print("\n✅ ALL TESTS PASSED!")
else:
    print(f"\n❌ TEST SUITE FAILED")

sys.exit(0 if result.wasSuccessful() else 1)
