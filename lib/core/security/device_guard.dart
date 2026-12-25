import 'secure_storage.dart';

class DeviceGuard {
  static const int maxFreeAccounts = 1;
  static const int maxPremiumAccounts = 3;

  /// يتحقق إذا كان الجهاز مسموح له بإضافة حساب جديد
  static Future<bool> canAddAccount({required bool isPremium}) async {
    final current = await SecureStorageService.getAccountsCount();
    final limit = isPremium ? maxPremiumAccounts : maxFreeAccounts;
    return current < limit;
  }

  /// يتحقق إذا كان المستخدم هو المطور (id == "1")
  static Future<bool> isDeveloper() async {
    final id = await SecureStorageService.getUserId();
    return id == '1';
  }
}
