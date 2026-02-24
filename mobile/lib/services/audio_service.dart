import 'package:record/record.dart';
import 'package:audioplayers/audioplayers.dart';
import 'package:path_provider/path_provider.dart';
import 'dart:io';

class AudioService {
  final AudioRecorder _recorder = AudioRecorder();
  final AudioPlayer _player = AudioPlayer();
  String? _currentRecordingPath;

  Future<bool> hasPermission() async {
    return await _recorder.hasPermission();
  }

  Future<void> startRecording() async {
    if (!await hasPermission()) {
      throw Exception('Microphone permission not granted');
    }

    final directory = await getTemporaryDirectory();
    _currentRecordingPath = '${directory.path}/recording_${DateTime.now().millisecondsSinceEpoch}.wav';

    await _recorder.start(
      RecordConfig(
        encoder: AudioEncoder.wav,
        sampleRate: 16000,
        numChannels: 1,
      ),
      path: _currentRecordingPath!,
    );
  }

  Future<String?> stopRecording() async {
    await _recorder.stop();
    return _currentRecordingPath;
  }

  Future<void> playAudio(String filePath) async {
    await _player.play(DeviceFileSource(filePath));
  }

  Future<void> playAudioFromBytes(List<int> bytes) async {
    final directory = await getTemporaryDirectory();
    final tempPath = '${directory.path}/temp_audio_${DateTime.now().millisecondsSinceEpoch}.mp3';
    await File(tempPath).writeAsBytes(bytes);
    await _player.play(DeviceFileSource(tempPath));
  }

  Future<void> stopPlayback() async {
    await _player.stop();
  }

  void dispose() {
    _recorder.dispose();
    _player.dispose();
  }
}
