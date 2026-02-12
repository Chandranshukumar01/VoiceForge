"""
VoiceForge Mobile - Flutter Companion App
Architecture & Design for "Lite Mode"
"""

# 📱 Mobile Architecture (Lite Mode)

VoiceForge Mobile is designed for low-latency on-device processing using Flutter and C++ FFI.

## Key Features
- **Local STT**: Powered by `whisper.cpp` via FFI. Support for tiny/base models.
- **Local TTS**: Optimized `Kokoro` or `Piper` engine for on-device synthesis.
- **Offline Caching**: All transcripts cached locally via `Hive` (NoSQL).
- **Jarvis Lite**: Chat interface to the local LLM running on the backend.
- **Accessibility**: High-contrast themes and screen-reader optimizations.

## 🛠️ Tech Stack
- **Flutter**: UI & App Logic
- **Riverpod**: State Management
- **Hive**: Local persistence
- **Dart FFI**: Interface with whisper.cpp (C++)
- **i18n**: Support for English and Spanish

## 🚀 Quick Start
```bash
cd mobile
flutter pub get
flutter run --release
```

## 📂 Structure
- `lib/features/transcription`: Whisper integration
- `lib/features/synthesis`: Kokoro/Piper integration
- `lib/features/agent`: Jarvis chat interface
- `lib/core/theme`: Accessibility & dark mode
