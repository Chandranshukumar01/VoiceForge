// VoiceForge Mobile - Basic Widget Test

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:voiceforge_mobile/main.dart';

void main() {
  testWidgets('App launches and shows auth gate', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(
      const ProviderScope(
        child: MyApp(),
      ),
    );

    // Wait for widgets to settle
    await tester.pumpAndSettle();

    // Verify that VoiceForge title or login screen is shown
    expect(find.text('VoiceForge'), findsOneWidget);
  });
}
