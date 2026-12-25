import 'update_model.dart';

class UpdateService {
  static const String currentVersion = '1.0.0 (1)';

  /// سيتم ربطه بالسيرفر لاحقاً لفحص التحديثات تلقائياً عند فتح التطبيق
  static Future<UpdateInfo?> checkForUpdate() async {
    // حالياً يرجع null إلى أن نبني السيرفر ونربطه
    return null;
  }

  /// تنزيل وتثبيت التحديث داخل التطبيق
  static Future<void> downloadAndInstall(
    UpdateInfo info, {
    required void Function(double progress) onProgress,
  }) async {
    // سيتم تفعيل التحميل والتثبيت المباشر عند ربط السيرفر
    onProgress(1.0);
  }
}
