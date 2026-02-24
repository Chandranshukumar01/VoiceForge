import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../providers/auth_provider.dart';
import '../services/audio_service.dart';
import '../services/api_service.dart';
import '../services/websocket_service.dart';

class HomeScreen extends ConsumerStatefulWidget {
  const HomeScreen({super.key});

  @override
  ConsumerState<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends ConsumerState<HomeScreen> {
  final _audioService = AudioService();
  final _apiService = ApiService();
  final _webSocketService = WebSocketService();
  
  bool _isRecording = false;
  String? _lastTranscription;
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _initWebSocket();
  }

  void _initWebSocket() {
    _webSocketService.onTranscript = (data) {
      setState(() {
        if (data['type'] == 'final') {
          _lastTranscription = data['text'];
        }
      });
    };
  }

  @override
  Widget build(BuildContext context) {
    final authState = ref.watch(authProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('VoiceForge'),
        actions: [
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: () {
              ref.read(authProvider.notifier).logout();
            },
          ),
        ],
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              // Welcome
              Text(
                'Welcome, ${authState.userEmail ?? 'User'}',
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 24),

              // Recording button
              Center(
                child: GestureDetector(
                  onTap: _toggleRecording,
                  child: AnimatedContainer(
                    duration: const Duration(milliseconds: 300),
                    width: 120,
                    height: 120,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: _isRecording ? Colors.red : Colors.blue,
                      boxShadow: [
                        BoxShadow(
                          color: (_isRecording ? Colors.red : Colors.blue).withOpacity(0.3),
                          blurRadius: 20,
                          spreadRadius: 5,
                        ),
                      ],
                    ),
                    child: Icon(
                      _isRecording ? Icons.stop : Icons.mic,
                      size: 48,
                      color: Colors.white,
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 16),
              Text(
                _isRecording ? 'Recording...' : 'Tap to record',
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.bodyLarge,
              ),
              const SizedBox(height: 32),

              // Transcription result
              if (_lastTranscription != null)
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16.0),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text(
                          'Transcription:',
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            color: Colors.grey,
                          ),
                        ),
                        const SizedBox(height: 8),
                        Text(_lastTranscription!),
                        const SizedBox(height: 16),
                        Row(
                          children: [
                            ElevatedButton.icon(
                              onPressed: _speakText,
                              icon: const Icon(Icons.volume_up),
                              label: const Text('Speak'),
                            ),
                            const SizedBox(width: 8),
                            IconButton(
                              onPressed: () {
                                setState(() {
                                  _lastTranscription = null;
                                });
                              },
                              icon: const Icon(Icons.clear),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),

              const Spacer(),

              // Quick actions
              const Text(
                'Quick Actions',
                style: TextStyle(fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 16),
              Row(
                children: [
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: _checkHealth,
                      icon: const Icon(Icons.health_and_safety),
                      label: const Text('Health'),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: _connectWebSocket,
                      icon: const Icon(Icons.wifi_tethering),
                      label: const Text('WS Connect'),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> _toggleRecording() async {
    if (_isRecording) {
      // Stop recording
      final path = await _audioService.stopRecording();
      setState(() {
        _isRecording = false;
        _isLoading = true;
      });

      if (path != null) {
        try {
          final result = await _apiService.transcribeAudio(path);
          setState(() {
            _lastTranscription = result['text'];
          });
        } catch (e) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Transcription failed: $e')),
          );
        }
      }

      setState(() {
        _isLoading = false;
      });
    } else {
      // Start recording
      try {
        await _audioService.startRecording();
        setState(() {
          _isRecording = true;
        });
      } catch (e) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed to start recording: $e')),
        );
      }
    }
  }

  Future<void> _speakText() async {
    if (_lastTranscription == null) return;

    try {
      final result = await _apiService.synthesizeSpeech(_lastTranscription!);
      // Play audio from result
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('TTS generated (audio playback placeholder)')),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('TTS failed: $e')),
      );
    }
  }

  Future<void> _checkHealth() async {
    try {
      final health = await _apiService.getHealth();
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Backend: ${health['status']}')),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Health check failed: $e')),
      );
    }
  }

  Future<void> _connectWebSocket() async {
    try {
      await _webSocketService.connect('mobile_${DateTime.now().millisecondsSinceEpoch}');
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('WebSocket connected')),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('WebSocket failed: $e')),
      );
    }
  }

  @override
  void dispose() {
    _audioService.dispose();
    _webSocketService.dispose();
    super.dispose();
  }
}
