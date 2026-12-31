import 'dart:convert';
import 'package:http/http.dart' as http;

/// Base URL cấu hình được qua --dart-define=API_BASE=...
const String apiBase = String.fromEnvironment(
  'API_BASE',
  defaultValue: 'http://localhost:8000',
);

class ChatMessage {
  final String role; // 'user' | 'assistant'
  final String content;

  ChatMessage({required this.role, required this.content});
}

class ApiService {
  /// Gọi POST /api/chat, trả về (reply, conversation_id).
  static Future<({String reply, String conversationId})> sendChat({
    required String message,
    String? conversationId,
  }) async {
    final url = Uri.parse('$apiBase/api/chat');
    final response = await http.post(
      url,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'message': message,
        if (conversationId != null) 'conversation_id': conversationId,
      }),
    ).timeout(const Duration(seconds: 60));

    if (response.statusCode != 200) {
      throw Exception('Lỗi server: ${response.statusCode}');
    }

    final data = jsonDecode(utf8.decode(response.bodyBytes));
    return (
      reply: data['reply'] as String,
      conversationId: data['conversation_id'] as String,
    );
  }
}