import 'package:flutter/material.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/theme_controller.dart';
import '../../../widgets/premium_badge.dart';
import '../../../widgets/verified_badge.dart';

class SettingsTab extends StatelessWidget {
  final ThemeController themeController;
  final VoidCallback onLogout;
  final VoidCallback onOpenProfile;

  const SettingsTab({
    super.key,
    required this.themeController,
    required this.onLogout,
    required this.onOpenProfile,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final cardColor = isDark ? AppColors.darkSurface : AppColors.lightSurface;

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 110),
      children: [
        Card(
          color: cardColor,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          child: Column(
            children: [
              ListTile(
                leading: const Icon(Icons.person_outline_rounded, color: AppColors.primary),
                title: const Text('الملف الشخصي'),
                trailing: const Icon(Icons.chevron_left_rounded),
                onTap: onOpenProfile,
              ),
              const Divider(height: 1),
              ListTile(
                leading: const PremiumBadge(size: 22),
                title: const Text('فكرت المميز (Premium)'),
                subtitle: const Text('3 حسابات، إيموجيات مخصصة، ملفات أكبر'),
                trailing: const Icon(Icons.chevron_left_rounded),
                onTap: () {},
              ),
              const Divider(height: 1),
              ListTile(
                leading: const VerifiedBadge(size: 22),
                title: const Text('التوثيق الرسمي'),
                subtitle: const Text('مقتصر على المطور، قناة فكرت، وOrdFather'),
                trailing: const Icon(Icons.chevron_left_rounded),
                onTap: () {},
              ),
            ],
          ),
        ),
        const SizedBox(height: 14),
        Card(
          color: cardColor,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          child: Column(
            children: [
              ValueListenableBuilder<ThemeMode>(
                valueListenable: themeController,
                builder: (_, mode, __) {
                  return SwitchListTile(
                    secondary: Icon(
                      mode == ThemeMode.dark ? Icons.dark_mode_rounded : Icons.light_mode_rounded,
                      color: AppColors.primary,
                    ),
                    title: const Text('الوضع الليلي'),
                    value: mode == ThemeMode.dark,
                    onChanged: (_) => themeController.toggleTheme(),
                  );
                },
              ),
              const Divider(height: 1),
              ListTile(
                leading: const Icon(Icons.settings_outlined, color: AppColors.primary),
                title: const Text('إعدادات التطبيق'),
                subtitle: const Text('الإشعارات، الخصوصية، التخزين'),
                trailing: const Icon(Icons.chevron_left_rounded),
                onTap: () {},
              ),
              const Divider(height: 1),
              ListTile(
                leading: const Icon(Icons.logout_rounded, color: Colors.redAccent),
                title: const Text('تسجيل الخروج', style: TextStyle(color: Colors.redAccent)),
                onTap: onLogout,
              ),
            ],
          ),
        ),
      ],
    );
  }
}
