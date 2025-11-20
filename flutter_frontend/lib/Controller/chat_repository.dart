import 'dart:convert';
import 'package:http/http.dart' as http;

import 'chat_message.dart';

class ChatRepository {
  final String _baseUrl = "xxxxxxx"; // عدّل IP حسب جهازك

  Future<String> sendMessageToApi(String chatId, String message) async {
    final url = Uri.parse('$_baseUrl/chat');
    try {
      final response = await http.post(
        url,
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'chat_id': chatId,
          'message': message,
        }),
      );

      if (response.statusCode == 200) {
        final responseBody = jsonDecode(response.body);
        return responseBody['reply'] ?? "No reply found.";
      } else {
        final errorBody = jsonDecode(response.body);
        return "Error: ${errorBody['error'] ?? 'Unknown server error'}";
      }
    } catch (e) {
      return "Error: Could not connect to the server. $e";
    }
  }

  // 🟢 دالة جديدة لجلب المحادثة من السيرفر
  Future<List<Map<String, dynamic>>> getMessages(String chatId) async {
    final url = Uri.parse('$_baseUrl/messages/$chatId');
    try {
      final response = await http.get(url);
      if (response.statusCode == 200) {
        return List<Map<String, dynamic>>.from(jsonDecode(response.body));
      } else {
        return [];
      }
    } catch (e) {
      return [];
    }
  }
  // في ملف chat_repository.dart


}
