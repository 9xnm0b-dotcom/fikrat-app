import 'dart:convert';
import 'package:http/http.dart' as http;

class ServerConfig {
  /// الرابط الثابت لملف التوجيه على GitHub (لا يتغير أبداً)
  static const String configUrl =
      'https://raw.githubusercontent.com/9xnm0b-dotcom/fikrat-app/main/server.json';

  /// الرابط الفعّال حالياً (يُحدَّث تلقائياً من server.json)
  static String baseUrl = 'http://127.0.0.1:8080';

  /// جلب آخر رابط نفق شغّال من GitHub قبل الاتصال بالسيرفر
  static Future<bool> syncBaseUrl() async {
    try {
      final uri = Uri.parse('$configUrl?t=${DateTime.now().millisecondsSinceEpoch}');
      final res = await http.get(uri).timeout(const Duration(seconds: 6));
      if (res.statusCode == 200) {
        final data = jsonDecode(res.body) as Map<String, dynamic>;
        final url = (data['baseUrl'] ?? '').toString().trim();
        if (url.startsWith('https://')) {
          baseUrl = url.endsWith('/') ? url.substring(0, url.length - 1) : url;
          return true;
        }
      }
    } catch (_) {}
    return false;
  }

  static String get healthUrl => '$baseUrl/api/health';
  static String get signupUrl => '$baseUrl/api/auth/signup';
  static String get loginUrl => '$baseUrl/api/auth/login';
  static String get updateUrl => '$baseUrl/api/update';
  static String get registerFcmUrl => '$baseUrl/api/notifications/register';
  static String get devStatsUrl => '$baseUrl/api/dev/stats';
  static String get devGrantUrl => '$baseUrl/api/dev/grant';
  static String get chatsUrl => '$baseUrl/api/chats';
  static String get messagesUrl => '$baseUrl/api/messages';
  static String get ordsUrl => '$baseUrl/api/ords';
}
