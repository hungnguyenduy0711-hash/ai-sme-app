import 'package:flutter/material.dart';
import 'chat_screen.dart';

void main() {
  runApp(const AiSmeApp());
}

class AiSmeApp extends StatelessWidget {
  const AiSmeApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'AI SME — Trợ lý kinh doanh',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.teal),
        useMaterial3: true,
      ),
      home: const ChatScreen(),
    );
  }
}