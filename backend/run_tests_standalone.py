"""
Standalone test runner to bypass conftest.py issues.
"""
import sys
import unittest.mock as mock

# Mock ALL problematic modules BEFORE any imports
sys.modules['pydub'] = mock.MagicMock()
sys.modules['pydub.AudioSegment'] = mock.MagicMock()
sys.modules['pydub.utils'] = mock.MagicMock()
sys.modules['pyaudioop'] = mock.MagicMock()
sys.modules['cv2'] = mock.MagicMock()
sys.modules['mediapipe'] = mock.MagicMock()

# Properly mock torch with ALL submodules
torch_mock = mock.MagicMock()
sys.modules['torch'] = torch_mock
sys.modules['torch.nn'] = mock.MagicMock()
sys.modules['torch.nn.functional'] = mock.MagicMock()
sys.modules['torch.optim'] = mock.MagicMock()
sys.modules['torch.utils'] = mock.MagicMock()
sys.modules['torchvision'] = mock.MagicMock()
sys.modules['transformers'] = mock.MagicMock()
sys.modules['whisper'] = mock.MagicMock()
sys.modules['faster_whisper'] = mock.MagicMock()
sys.modules['edge_tts'] = mock.MagicMock()
sys.modules['sentence_transformers'] = mock.MagicMock()
sys.modules['ollama'] = mock.MagicMock()
sys.modules['coqui_tts'] = mock.MagicMock()
sys.modules['kokoro'] = mock.MagicMock()
sys.modules['pyannote_audio'] = mock.MagicMock()
sys.modules['demucs'] = mock.MagicMock()
sys.modules['noisereduce'] = mock.MagicMock()
sys.modules['speechbrain'] = mock.MagicMock()
sys.modules['presidio_analyzer'] = mock.MagicMock()
sys.modules['presidio_anonymizer'] = mock.MagicMock()
sys.modules['opentelemetry'] = mock.MagicMock()
sys.modules['opentelemetry.trace'] = mock.MagicMock()
sys.modules['opentelemetry.sdk'] = mock.MagicMock()
sys.modules['opentelemetry.sdk.trace'] = mock.MagicMock()
sys.modules['opentelemetry.sdk.trace.export'] = mock.MagicMock()
sys.modules['opentelemetry.exporter'] = mock.MagicMock()
sys.modules['opentelemetry.exporter.otlp'] = mock.MagicMock()
sys.modules['nltk'] = mock.MagicMock()
sys.modules['scipy'] = mock.MagicMock()
sys.modules['scipy.stats'] = mock.MagicMock()
sys.modules['sklearn'] = mock.MagicMock()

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
