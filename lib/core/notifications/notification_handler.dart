import 'package:flutter/material.dart';
import '../../screens/chat/chat_screen.dart';

class NotificationHandler {
  /// فتح المحادثة المطلوبة مباشرة عند الضغط على الإشعار
  static void handleTap(BuildContext context, Map<String, dynamic> data) {
    final title = data['title']?.toString() ?? 'محادثة';
    final isVerified = data['verified'] == true;

    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => ChatScreen(
          title: title,
          isVerified: isVerified,
        ),
      ),
    );
  }
}
