import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:web_socket_channel/web_socket_channel.dart';
import 'package:web_socket_channel/io.dart';

/// WebSocket service for real-time transcription streaming
class WebSocketService {
  static final WebSocketService _instance = WebSocketService._internal();
  factory WebSocketService() => _instance;
  WebSocketService._internal();

  WebSocketChannel? _channel;
  StreamController<Map<String, dynamic>>? _transcriptController;
  bool _isConnected = false;
  String? _clientId;

  // Callbacks
  Function(Map<String, dynamic>)? onTranscript;
  Function(String)? onError;
  Function()? onConnected;
  Function()? onDisconnected;

  bool get isConnected => _isConnected;

  /// Connect to WebSocket server
  Future<void> connect(String serverUrl, {String? clientId}) async {
    try {
      _clientId = clientId ?? _generateClientId();
      final wsUrl = '$serverUrl/ws/transcribe?client_id=$_clientId';
      
      _channel = IOWebSocketChannel.connect(wsUrl);
      _transcriptController = StreamController<Map<String, dynamic>>.broadcast();
      
      // Listen to messages
      _channel!.stream.listen(
        (message) => _handleMessage(message),
        onError: (error) {
          _isConnected = false;
          onError?.call('WebSocket error: $error');
        },
        onDone: () {
          _isConnected = false;
          onDisconnected?.call();
        },
      );
      
      _isConnected = true;
      onConnected?.call();
      
    } catch (e) {
      _isConnected = false;
      onError?.call('Connection failed: $e');
      rethrow;
    }
  }

  /// Start transcription session
  void startTranscription({
    String language = 'en-US',
    String model = 'whisper-tiny',
    bool enableDiarization = false,
  }) {
    if (!_isConnected) {
      throw Exception('WebSocket not connected');
    }
    
    _sendMessage({
      'type': 'start',
      'config': {
        'language': language,
        'model': model,
        'enable_diarization': enableDiarization,
      },
    });
  }

  /// Send audio chunk for transcription
  void sendAudioChunk(List<int> audioData) {
    if (!_isConnected) {
      throw Exception('WebSocket not connected');
    }
    
    // Convert audio bytes to base64
    final base64Audio = base64Encode(audioData);
    
    _sendMessage({
      'type': 'audio',
      'data': base64Audio,
    });
  }

  /// Stop transcription and get final result
  void stopTranscription() {
    if (!_isConnected) return;
    
    _sendMessage({
      'type': 'stop',
    });
  }

  /// Disconnect from WebSocket
  Future<void> disconnect() async {
    _channel?.sink.close();
    _isConnected = false;
    await _transcriptController?.close();
  }

  /// Handle incoming WebSocket messages
  void _handleMessage(dynamic message) {
    try {
      final data = jsonDecode(message as String);
      final msgType = data['type'] as String?;
      
      switch (msgType) {
        case 'partial':
          // Partial transcription result
          _transcriptController?.add({
            'type': 'partial',
            'text': data['text'],
            'confidence': data['confidence'],
            'isFinal': false,
          });
          onTranscript?.call(data);
          break;
          
        case 'final':
          // Final transcription result
          _transcriptController?.add({
            'type': 'final',
            'text': data['text'],
            'duration': data['duration'],
            'wordCount': data['word_count'],
            'isFinal': true,
          });
          onTranscript?.call(data);
          break;
          
        case 'status':
          // Status update
          print('WebSocket status: ${data['status']}');
          break;
          
        case 'error':
          // Error from server
          onError?.call(data['error'] ?? 'Unknown error');
          break;
          
        default:
          print('Unknown message type: $msgType');
      }
    } catch (e) {
      print('Error handling message: $e');
    }
  }

  /// Send message to server
  void _sendMessage(Map<String, dynamic> message) {
    _channel?.sink.add(jsonEncode(message));
  }

  /// Generate unique client ID
  String _generateClientId() {
    return 'mobile_${DateTime.now().millisecondsSinceEpoch}_${Random().nextInt(10000)}';
  }

  /// Stream of transcription results
  Stream<Map<String, dynamic>> get transcriptStream {
    return _transcriptController?.stream ?? Stream.empty();
  }
}
