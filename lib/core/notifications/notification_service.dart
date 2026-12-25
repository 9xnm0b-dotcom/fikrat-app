class NotificationService {
  static String? _fcmToken;

  /// تهيئة FCM وطلب صلاحية الإشعارات من أندرويد (يتم تفعيلها بعد إضافة google-services.json)
  static Future<void> initialize() async {
    // Firebase.initializeApp() + FirebaseMessaging.instance.requestPermission()
  }

  /// حفظ التوكن الخاص بالجهاز لإرساله لاحقاً إلى السيرفر (/api/notifications/register)
  static void setToken(String token) {
    _fcmToken = token;
  }

  static String? get token => _fcmToken;
}
