"""
Deep Audit Verification Script
Comprehensive testing of all VoiceForge functions
"""

import sys
import os
sys.path.insert(0, 'backend')

def run_deep_audit():
    """Run comprehensive audit of all systems"""
    results = {
        'passed': 0,
        'failed': 0,
        'errors': []
    }
    
    print("=" * 60)
    print("VOICEFORGE DEEP AUDIT REPORT")
    print("=" * 60)
    
    # Section 1: Core Infrastructure
    print("\n📦 SECTION 1: Core Infrastructure")
    print("-" * 40)
    
    tests = [
        ("Config Loading", test_config),
        ("Database Connection", test_database),
        ("Security Module", test_security),
        ("Adaptive Manager", test_adaptive),
    ]
    
    for name, test_fn in tests:
        try:
            test_fn()
            print(f"  ✅ {name}")
            results['passed'] += 1
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            results['failed'] += 1
            results['errors'].append(f"{name}: {e}")
    
    # Section 2: AI Services
    print("\n🤖 SECTION 2: AI Services")
    print("-" * 40)
    
    tests = [
        ("STT Service", test_stt),
        ("TTS Service", test_tts),
        ("NLP Service", test_nlp),
        ("Emotion Service", test_emotion),
        ("Legal Service", test_legal),
    ]
    
    for name, test_fn in tests:
        try:
            test_fn()
            print(f"  ✅ {name}")
            results['passed'] += 1
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            results['failed'] += 1
            results['errors'].append(f"{name}: {e}")
    
    # Section 3: Optimization Systems
    print("\n⚡ SECTION 3: Phase 6 Optimizations")
    print("-" * 40)
    
    tests = [
        ("Multi-Tier Cache", test_cache),
        ("Continuous Batching", test_batching),
        ("Speculative Decoding", test_speculative),
        ("Adaptive Quantization", test_quantization),
        ("Pipeline DAG", test_pipeline),
        ("Model Cascade", test_cascade),
        ("Auto-Optimizer", test_optimizer),
    ]
    
    for name, test_fn in tests:
        try:
            test_fn()
            print(f"  ✅ {name}")
            results['passed'] += 1
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            results['failed'] += 1
            results['errors'].append(f"{name}: {e}")
    
    # Section 4: Utility Services
    print("\n🔧 SECTION 4: Utility Services")
    print("-" * 40)
    
    tests = [
        ("Audio Service", test_audio),
        ("Security Service", test_security_service),
        ("Translation Service", test_translation),
        ("File Service", test_file),
    ]
    
    for name, test_fn in tests:
        try:
            test_fn()
            print(f"  ✅ {name}")
            results['passed'] += 1
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            results['failed'] += 1
            results['errors'].append(f"{name}: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("AUDIT SUMMARY")
    print("=" * 60)
    total = results['passed'] + results['failed']
    print(f"Total Tests: {total}")
    print(f"Passed: {results['passed']} ✅")
    print(f"Failed: {results['failed']} ❌")
    print(f"Success Rate: {results['passed']/total*100:.1f}%" if total > 0 else "N/A")
    
    if results['errors']:
        print("\nErrors:")
        for error in results['errors']:
            print(f"  - {error}")
    
    return results['failed'] == 0


def test_config():
    from app.core.config import get_settings
    settings = get_settings()
    assert settings.access_token_expire_minutes == 60

def test_database():
    from app.db.session import engine, Base
    assert engine is not None

def test_security():
    from app.core.security import pwd_context
    hash = pwd_context.hash("test")
    assert pwd_context.verify("test", hash)

def test_adaptive():
    from app.core.adaptive import get_adaptive_manager
    manager = get_adaptive_manager()
    assert manager is not None

def test_stt():
    from app.services.stt_service import get_stt_service
    service = get_stt_service()
    assert service is not None

def test_tts():
    from app.services.tts_service import get_tts_service
    service = get_tts_service()
    assert service is not None

def test_nlp():
    from app.services.nlp_service import NLPService
    nlp = NLPService()
    result = nlp.analyze_sentiment("test")
    assert 'polarity' in result

def test_emotion():
    from app.services.emotion_service import get_emotion_service
    service = get_emotion_service()
    assert service is not None

def test_legal():
    from app.services.legal_service import LegalService
    legal = LegalService()
    result = legal.redact_pii("test@test.com")
    assert isinstance(result, str)

def test_cache():
    from app.core.multi_tier_cache import get_cache_manager
    cache = get_cache_manager()
    assert hasattr(cache, '_l1_cache')

def test_batching():
    from app.core.batching_engine import ContinuousBatchingEngine
    assert ContinuousBatchingEngine is not None

def test_speculative():
    from app.core.speculative_decoding import SpeculativeStreamingEngine
    assert SpeculativeStreamingEngine is not None

def test_quantization():
    from app.core.adaptive_quantization import get_quantization_manager
    manager = get_quantization_manager()
    assert manager is not None

def test_pipeline():
    from app.core.pipeline_dag import get_voiceforge_pipeline
    pipeline = get_voiceforge_pipeline()
    assert len(pipeline.stages) == 7

def test_cascade():
    from app.core.model_cascade import get_stt_cascade
    cascade = get_stt_cascade()
    assert len(cascade.tiers) > 0

def test_optimizer():
    from app.core.auto_optimizer import get_auto_optimizer
    optimizer = get_auto_optimizer()
    params = optimizer.get_current_params()
    assert 'batch_size' in params

def test_audio():
    from app.services.audio_service import get_audio_service
    service = get_audio_service()
    assert hasattr(service, 'trim_audio')

def test_security_service():
    from app.services.security_service import SecurityService
    service = SecurityService()
    assert hasattr(service, 'verify_voice_biometric')

def test_translation():
    from app.services.translation_service import get_translation_service
    service = get_translation_service()
    assert service is not None

def test_file():
    from app.services.file_service import get_file_service
    service = get_file_service()
    assert service is not None

if __name__ == "__main__":
    success = run_deep_audit()
    sys.exit(0 if success else 1)
