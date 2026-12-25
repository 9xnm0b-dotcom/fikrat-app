import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class SecureStorageService {
  static const _storage = FlutterSecureStorage();
  static const _tokenKey = 'fikrat_auth_token';
  static const _userIdKey = 'fikrat_user_id';
  static const _accountsCountKey = 'fikrat_accounts_count';

  static Future<void> saveToken(String token) async {
    await _storage.write(key: _tokenKey, value: token);
  }

  static Future<String?> getToken() async {
    return await _storage.read(key: _tokenKey);
  }

  static Future<void> saveUserId(String userId) async {
    await _storage.write(key: _userIdKey, value: userId);
  }

  static Future<String?> getUserId() async {
    return await _storage.read(key: _userIdKey);
  }

  static Future<int> getAccountsCount() async {
    final val = await _storage.read(key: _accountsCountKey);
    return int.tryParse(val ?? '0') ?? 0;
  }

  static Future<void> setAccountsCount(int count) async {
    await _storage.write(key: _accountsCountKey, value: count.toString());
  }

  static Future<void> clearSession() async {
    await _storage.delete(key: _tokenKey);
    await _storage.delete(key: _userIdKey);
  }
}
