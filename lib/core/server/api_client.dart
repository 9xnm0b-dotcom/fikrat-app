import 'dart:convert';
import 'package:http/http.dart' as http;
import '../security/secure_storage.dart';

class ApiClient {
  static Future> _headers() async {
    final token = await SecureStorageService.getToken();
    return {
      'Content-Type': 'application/json',
      if (token != null && token.isNotEmpty) 'Authorization': 'Bearer $token',
    };
  }

  static Future<http.Response> get(String url) async {
    return http.get(Uri.parse(url), headers: await _headers());
  }

  static Future<http.Response> post(String url, Map<String, dynamic> body) async {
    return http.post(
      Uri.parse(url),
      headers: await _headers(),
      body: jsonEncode(body),
    );
  }
}
