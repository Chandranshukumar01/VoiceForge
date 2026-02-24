import 'dart:async';
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:flutter_local_notifications/flutter_local_notifications.dart';

/// Push notification service for VoiceForge mobile app
class NotificationService {
  static final NotificationService _instance = NotificationService._internal();
  factory NotificationService() => _instance;
  NotificationService._internal();

  final FlutterLocalNotificationsPlugin _notifications = 
      FlutterLocalNotificationsPlugin();
  
  bool _initialized = false;

  /// Initialize notification service
  Future<void> initialize() async {
    if (_initialized) return;

    const androidSettings = AndroidInitializationSettings('@mipmap/ic_launcher');
    const iosSettings = DarwinInitializationSettings(
      requestAlertPermission: true,
      requestBadgePermission: true,
      requestSoundPermission: true,
    );

    const initSettings = InitializationSettings(
      android: androidSettings,
      iOS: iosSettings,
    );

    await _notifications.initialize(
      initSettings,
      onDidReceiveNotificationResponse: _onNotificationTap,
    );

    _initialized = true;
  }

  /// Show transcription complete notification
  Future<void> showTranscriptionComplete({
    required String transcriptId,
    required String title,
    required String preview,
  }) async {
    const androidDetails = AndroidNotificationDetails(
      'transcription_channel',
      'Transcriptions',
      channelDescription: 'Transcription completion notifications',
      importance: Importance.high,
      priority: Priority.high,
    );

    const iosDetails = DarwinNotificationDetails(
      presentAlert: true,
      presentBadge: true,
      presentSound: true,
    );

    const details = NotificationDetails(
      android: androidDetails,
      iOS: iosDetails,
    );

    await _notifications.show(
      transcriptId.hashCode,
      'Transcription Complete: $title',
      preview,
      details,
      payload: jsonEncode({'type': 'transcription', 'id': transcriptId}),
    );
  }

  /// Show real-time transcription update
  Future<void> showLiveUpdate({
    required String text,
    required double confidence,
  }) async {
    // Only show if confidence is high enough
    if (confidence < 0.7) return;

    const androidDetails = AndroidNotificationDetails(
      'live_channel',
      'Live Transcription',
      channelDescription: 'Real-time transcription updates',
      importance: Importance.low,
      priority: Priority.low,
      ongoing: true,
    );

    const details = NotificationDetails(android: androidDetails);

    await _notifications.show(
      0,
      'Live Transcription',
      text,
      details,
    );
  }

  /// Handle notification tap
  void _onNotificationTap(NotificationResponse response) {
    if (response.payload == null) return;
    
    try {
      final data = jsonDecode(response.payload!);
      final type = data['type'] as String?;
      
      switch (type) {
        case 'transcription':
          // Navigate to transcript view
          final id = data['id'];
          print('Open transcript: $id');
          break;
      }
    } catch (e) {
      print('Error handling notification tap: $e');
    }
  }

  /// Cancel all notifications
  Future<void> cancelAll() async {
    await _notifications.cancelAll();
  }
}

/// Offline queue service for storing transcriptions when offline
class OfflineQueueService {
  static final OfflineQueueService _instance = OfflineQueueService._internal();
  factory OfflineQueueService() => _instance;
  OfflineQueueService._internal();

  final List<Map<String, dynamic>> _queue = [];
  bool _isProcessing = false;

  /// Add audio file to offline queue
  void addToQueue({
    required String filePath,
    required String language,
    required DateTime timestamp,
  }) {
    _queue.add({
      'filePath': filePath,
      'language': language,
      'timestamp': timestamp.toIso8601String(),
      'retryCount': 0,
    });
    
    print('Added to offline queue: $filePath');
  }

  /// Process offline queue when connection restored
  Future<void> processQueue(Function(Map<String, dynamic>) processor) async {
    if (_isProcessing || _queue.isEmpty) return;
    
    _isProcessing = true;
    
    final items = List<Map<String, dynamic>>.from(_queue);
    _queue.clear();
    
    for (final item in items) {
      try {
        await processor(item);
      } catch (e) {
        // Re-queue if failed and retry count < 3
        final retryCount = (item['retryCount'] as int) + 1;
        if (retryCount < 3) {
          item['retryCount'] = retryCount;
          _queue.add(item);
        }
      }
    }
    
    _isProcessing = false;
  }

  /// Get queue length
  int get queueLength => _queue.length;

  /// Clear queue
  void clearQueue() {
    _queue.clear();
  }
}

/// Voice biometric service for mobile authentication
class VoiceBiometricService {
  static final VoiceBiometricService _instance = VoiceBiometricService._internal();
  factory VoiceBiometricService() => _instance;
  VoiceBiometricService._internal();

  bool _isEnrolled = false;
  String? _enrollmentId;

  /// Check if voice biometric is enrolled
  bool get isEnrolled => _isEnrolled;

  /// Enroll voice biometric
  Future<void> enroll({
    required List<int> audioSamples,
    required String userId,
  }) async {
    // TODO: Integrate with backend voice biometric API
    // Send audio samples for enrollment
    
    _isEnrolled = true;
    _enrollmentId = '${userId}_voice_${DateTime.now().millisecondsSinceEpoch}';
    
    print('Voice biometric enrolled: $_enrollmentId');
  }

  /// Verify voice biometric
  Future<bool> verify({
    required List<int> audioSample,
    required String userId,
  }) async {
    if (!_isEnrolled) {
      throw Exception('Voice biometric not enrolled');
    }

    // TODO: Send audio to backend for verification
    // Return true if match, false otherwise
    
    return true; // Placeholder
  }

  /// Delete enrollment
  Future<void> deleteEnrollment() async {
    _isEnrolled = false;
    _enrollmentId = null;
  }
}
