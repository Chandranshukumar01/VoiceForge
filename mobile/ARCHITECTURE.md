# Mobile Architecture & Design

## 📐 Data Flow
```mermaid
graph TD
    UI[Flutter UI] --> STATE[State Management (Riverpod)]
    STATE --> REPO[Repository Layer]
    REPO --> API[REST API (Dio)]
    REPO --> WS[WebSocket (Socket.IO)]
    REPO --> LOCAL[Local Storage (Hive)]
```

## 🔐 Authentication
- **Login**: POST `/api/v1/auth/login` → Receive JWT
- **Storage**: Store JWT in Secure Storage (Keychain/Keystore)
- **Interceptor**: Add `Authorization: Bearer <token>` to all Dio requests

## 🎤 Real-time Transcription
- **Protocol**: Socket.IO
- **Event**: `audio_stream` (Binary chunks)
- **Response**: `transcription_update` (JSON)

### WebSocket Events
| Event | Direction | Payload | Description |
|-------|-----------|---------|-------------|
| `join` | Client->Server | `{ "room": "session_id" }` | Join session room |
| `audio` | Client->Server | `ArrayBuffer` | Raw audio data (16kHz PCM) |
| `transcript` | Server->Client | `{ "text": "...", "is_final": false }` | Partial result |

## 📂 Project Structure (Proposed)
```
lib/
├── main.dart
├── core/
│   ├── api/          # Dio client setup
│   ├── constants/    # API URLs, Colors
│   └── errors/       # Exception handlers
├── features/
│   ├── auth/
│   │   ├── data/
│   │   ├── domain/
│   │   └── presentation/  # LoginScreen
│   ├── record/
│   │   ├── data/
│   │   └── presentation/  # TranscribeScreen
│   └── history/
│       └── presentation/  # NotesListScreen
└── shared/
    └── widgets/      # Common UI components
```
