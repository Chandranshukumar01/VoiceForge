# Mobile Companion App - Phase 13 Walkthrough

We have successfully built the core foundation and primary voice features of the VoiceForge Mobile Companion app.

## Features Implemented

### 1. Real-Time Transcription (Phase 13.3)
Users can record audio directly from their phone and see results streamed back in real-time.
- **Audio Service**: Precision PCM16 recording at 16kHz for backend compatibility.
- **WebSocket Streaming**: Binary audio chunks are sent via a dedicated socket for minimal latency.
- **Reactive UI**: Implemented with Riverpod for real-time state updates.

### 2. Speech Synthesis / TTS (Phase 13.4)
A full-featured synthesis dashboard to convert text to neural speech.
- **Voice Selection**: Dynamically fetches the list of 300+ neural voices from the backend.
- **Parameter Control**: Adjustable speaking rate and pitch.
- **Streaming Playback**: Audio is synthesized on the backend and streamed to the mobile device as binary chunks, then played back immediately.

### 3. Authentication & State (Phase 13.2)
- **JWT Authentication**: Secure login and registration with token storage via `flutter_secure_storage`.
- **Route Protection**: `AuthGate` redirects unauthenticated users.
- **Profile Management**: View user details and logout.
- **UI**: Material Design 3 forms with validation.

### 4. Offline Capabilities (Phase 13.5)
- **Local Caching**: Transcripts are saved to a Hive database.
- **Connectivity Detection**: `NetworkStatus` provider monitors online/offline state.
- **Auto-Sync**: Pushes unsynced transcripts to the backend when connection is restored.

### 5. Accessibility & Localization (Phase 15)
- **Localization**: Full i18n support with `flutter_localizations` (Base: English + Spanish).
- **Visual Accessibility**: 
  - **High Contrast Theme**: Toggleable B&W theme for low vision users.
  - **Settings Screen**: Central hub for app preferences.
  - **Font Scaling**: UI respects system font size changes.
  - **Language Switcher**: Dynamic locale switching (en/es).
- **Semantics**: Screen reader support for all interactive elements.

### 6. Security Hardening (Phase 16)
- **Rate Limiting**:
  - Global protection + Strict limits on Auth (5 req/min) & AI (10 req/min).
  - Uses `slowapi` backed by Redis.
- **Data Encryption**:
  - **At-Rest Encryption**: User names and Transcript text are encrypted using Fernet (AES).
  - **TypeDecorator**: Transparent read/write via SQLAlchemy `EncryptedString`.
- **Security Headers**:
  - Enforced HSTS, CSP, and Anti-Clickjacking headers on all responses.

### 7. CI/CD & Deployment (Phase 17)
- **GitHub Actions**: Automated testing pipeline (`backend-ci.yml`) runs linting and tests on every push.
- **Docker**:
  - **Containerization**: Multi-stage `Dockerfile` (python:3.10-slim) for optimized production images.
  - **Orchestration**: `docker-compose.yml` manages the API and Redis services together.

## Architecture Highlights
- **Framework**: Flutter (Dart)
- **State Management**: flutter_riverpod (Clean separation of concerns)
- **Networking**: Dio (REST) + web_socket_channel (Streaming)
- **Local Storage**: Hive (NoSQL) for offline data

## Code Snapshot: Synthesis logic
The `TtsController` manages the state of the synthesis flow:
```dart
Future<void> synthesizeAndPlay(String text, String clientId) async {
  state = state.copyWith(isSynthesizing: true);
  try {
    final path = await _ttsService.synthesize(
      clientId: clientId,
      text: text,
      voice: state.selectedVoice,
      rate: state.rate,
      pitch: state.pitch,
    );
    state = state.copyWith(isSynthesizing: false, lastAudioPath: path);
    await playLastAudio(); // Instant playback
  } catch (e) {
    state = state.copyWith(isSynthesizing: false, error: e.toString());
  }
}
```

## How to Test
1. **Start Backend**: Ensure your FastAPI backend is running (even without Docker, you can run `python -m app.main` in the backend folder).
2. **Launch App**: 
   ```bash
   cd mobile
   flutter run
   ```
3. **Explore**:
   - Use the bottom navigation to switch between **Transcribe** and **Synthesize**.
   - Tap the Mic to record.
   - Enter text in the Synthesis tab to hear it spoken.
