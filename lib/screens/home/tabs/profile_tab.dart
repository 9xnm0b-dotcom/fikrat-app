import 'package:flutter/material.dart';
import '../../../core/theme/app_colors.dart';
import '../../../widgets/verified_badge.dart';

class ProfileTab extends StatelessWidget {
  final bool isDeveloper;

  const ProfileTab({super.key, this.isDeveloper = false});

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final cardColor = isDark ? AppColors.darkSurface : AppColors.lightSurface;

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 24, 16, 110),
      children: [
        Center(
          child: Stack(
            children: [
              CircleAvatar(
                radius: 48,
                backgroundColor: AppColors.primary.withValues(alpha: 0.2),
                child: const Icon(Icons.person_rounded, size: 52, color: AppColors.primary),
              ),
              Positioned(
                bottom: 0,
                right: 0,
                child: CircleAvatar(
                  radius: 16,
                  backgroundColor: AppColors.primary,
                  child: const Icon(Icons.camera_alt_rounded, size: 16, color: Colors.white),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 14),
        Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(
              isDeveloper ? 'حيدر فكرت' : 'مستخدم فكرت',
              style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold),
            ),
            if (isDeveloper) ...[
              const SizedBox(width: 6),
              const VerifiedBadge(size: 20),
            ],
          ],
        ),
        const SizedBox(height: 4),
        Text(
          isDeveloper ? '@dev_1' : '@username',
          textAlign: TextAlign.center,
          style: const TextStyle(color: Colors.grey, fontSize: 14),
        ),
        const SizedBox(height: 24),
        Card(
          color: cardColor,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          child: const Column(
            children: [
              ListTile(
                leading: Icon(Icons.info_outline_rounded, color: AppColors.primary),
                title: Text('النبذة التعريفية'),
                subtitle: Text('أستخدم تطبيق فكرت'),
              ),
              Divider(height: 1),
              ListTile(
                leading: Icon(Icons.devices_rounded, color: AppColors.primary),
                title: Text('حد الحسابات على الجهاز'),
                subtitle: Text('حساب واحد (العادي) / 3 حسابات (المميز)'),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
