# VoiceForge Mobile Companion

The official mobile companion app for the VoiceForge platform. Built with **Flutter**, this app provides real-time speech-to-text, text-to-speech synthesis, and authenticated access to user data.

## 📱 Features

1.  **Real-time Transcription**: Stream audio directly to the backend via WebSockets for instant text results.
2.  **Speech Synthesis**: Convert text to lifelike speech using 300+ neural voices.
3.  **Offline Support**: Automatically caches transcripts locally and syncs when back online using Hive.
4.  **Secure Authentication**: JWT-based login and registration with secure token storage.
5.  **Dark Mode**: Optimized specificially for AMOLED screens.

## 🛠 Tech Stack

-   **Framework**: Flutter (Dart)
-   **State Management**: `flutter_riverpod`
-   **Navigation**: `MaterialApp` with `AuthGate`
-   **Networking**:
    -   `dio`: REST API calls
    -   `web_socket_channel`: WebSocket streaming
-   **Local Storage**:
    -   `hive`: NoSQL database for offline data
    -   `flutter_secure_storage`: Keychain/Keystore for JWT
-   **Audio**:
    -   `record`: High-performance audio recording (PCM16)
    -   `audioplayers`: playback of synthesized audio

## 🚀 Getting Started

### Prerequisites

1.  **Flutter SDK**: Version 3.0.0 or higher.
2.  **VoiceForge Backend**: Must be running locally or remotely.
    -   Update `lib/features/auth/presentation/auth_provider.dart` with your backend URL (default: `http://10.0.2.2:8000` for Android Emulator).
    -   Update `lib/features/transcription/presentation/transcription_provider.dart` with WebSocket URL.

### Installation

1.  Install dependencies:
    ```bash
    flutter pub get
    ```

2.  Run the app:
    ```bash
    flutter run
    ```

## 📂 Project Structure

```
lib/
├── core/
│   ├── network/       # Network status monitoring
│   └── offline/       # Hive models and sync service
├── features/
│   ├── auth/          # Login, Register, Profile
│   ├── transcription/ # Recording & STT logic
│   └── synthesis/     # TTS logic & UI
└── main.dart          # Entry point & App Shell
```

## 🔄 Offline Sync Architecture

The app uses `connectivity_plus` to monitor network state.
-   **Offline**: Finished transcripts are saved to Hive with `isSynced: false`.
-   **Online**: `SyncService` detects connection and pushes pending items to the backend.

## 🧪 Testing

Run standard Flutter tests:
```bash
flutter test
```
