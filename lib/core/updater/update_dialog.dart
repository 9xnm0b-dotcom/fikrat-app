import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'update_model.dart';
import '../theme/app_colors.dart';

class UpdateDialog extends StatelessWidget {
  final UpdateInfo info;
  final VoidCallback onUpdatePressed;

  const UpdateDialog({
    super.key,
    required this.info,
    required this.onUpdatePressed,
  });

  static Future<void> show(
    BuildContext context, {
    required UpdateInfo info,
    required VoidCallback onUpdatePressed,
  }) {
    return showDialog(
      context: context,
      barrierDismissible: !info.isMandatory,
      builder: (_) => PopScope(
        canPop: !info.isMandatory,
        child: UpdateDialog(info: info, onUpdatePressed: onUpdatePressed),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final bgColor = isDark ? const Color(0xFF141619) : Colors.white;
    final cardColor = isDark ? const Color(0xFF1F2328) : const Color(0xFFF1F5F9);
    final borderColor = isDark ? Colors.white24 : Colors.black12;
    final textColor = isDark ? Colors.white : AppColors.lightText;
    final subColor = isDark ? Colors.white70 : AppColors.lightSubtext;

    return Directionality(
      textDirection: TextDirection.rtl,
      child: Dialog(
        backgroundColor: bgColor,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
        insetPadding: const EdgeInsets.symmetric(horizontal: 20, vertical: 24),
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                'فكرت',
                style: TextStyle(color: subColor, fontSize: 13, fontWeight: FontWeight.w600),
              ),
              const SizedBox(height: 6),
              Text(
                'تحديث جديد متاح',
                style: TextStyle(color: textColor, fontSize: 22, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 4),
              Text(
                info.isMandatory
                    ? 'يجب تحديث تطبيق فكرت للمتابعة'
                    : 'يتوفر إصدار جديد من تطبيق فكرت',
                style: TextStyle(color: subColor, fontSize: 13),
              ),
              const SizedBox(height: 16),

              // بطاقتا مقارنة الإصدارات
              Row(
                children: [
                  Expanded(
                    child: _VersionCard(
                      label: 'الإصدار المثبت',
                      version: info.installedVersion,
                      bgColor: cardColor,
                      borderColor: borderColor,
                      textColor: textColor,
                      subColor: subColor,
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: _VersionCard(
                      label: 'أحدث إصدار',
                      version: info.latestVersion,
                      bgColor: cardColor,
                      borderColor: borderColor,
                      textColor: textColor,
                      subColor: subColor,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),

              Text(
                'حجم التنزيل: ${info.downloadSize}',
                style: TextStyle(color: subColor, fontSize: 12),
                textAlign: TextAlign.left,
              ),
              const SizedBox(height: 14),

              Text(
                'ما الجديد',
                style: TextStyle(color: textColor, fontSize: 15, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 8),

              ConstrainedBox(
                constraints: const BoxConstraints(maxHeight: 170),
                child: SingleChildScrollView(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: info.changelog
                        .map((item) => Padding(
                              padding: const EdgeInsets.only(bottom: 6),
                              child: Row(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text('• ', style: TextStyle(color: textColor, fontSize: 14)),
                                  Expanded(
                                    child: Text(item, style: TextStyle(color: subColor, fontSize: 13, height: 1.4)),
                                  ),
                                ],
                              ),
                            ))
                        .toList(),
                  ),
                ),
              ),
              const SizedBox(height: 18),

              // الزر الأساسي: تحديث
              ElevatedButton(
                onPressed: onUpdatePressed,
                style: ElevatedButton.styleFrom(
                  backgroundColor: isDark ? Colors.white : AppColors.primary,
                  foregroundColor: isDark ? Colors.black : Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 14),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                ),
                child: const Text('تحديث', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
              ),
              const SizedBox(height: 10),

              // الزر الثاني: لاحقاً (للعادي) أو خروج من التطبيق (للإجباري)
              OutlinedButton(
                onPressed: () {
                  if (info.isMandatory) {
                    SystemNavigator.pop();
                  } else {
                    Navigator.of(context).pop();
                  }
                },
                style: OutlinedButton.styleFrom(
                  foregroundColor: textColor,
                  side: BorderSide(color: borderColor),
                  padding: const EdgeInsets.symmetric(vertical: 14),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                ),
                child: Text(
                  info.isMandatory ? 'خروج من التطبيق' : 'لاحقاً',
                  style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _VersionCard extends StatelessWidget {
  final String label;
  final String version;
  final Color bgColor;
  final Color borderColor;
  final Color textColor;
  final Color subColor;

  const _VersionCard({
    required this.label,
    required this.version,
    required this.bgColor,
    required this.borderColor,
    required this.textColor,
    required this.subColor,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 14),
      decoration: BoxDecoration(
        color: bgColor,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: borderColor),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: TextStyle(color: subColor, fontSize: 11)),
          const SizedBox(height: 6),
          Text(version, style: TextStyle(color: textColor, fontSize: 16, fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }
}
