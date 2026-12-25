import 'package:flutter/material.dart';
import '../../core/theme/app_colors.dart';
import 'dev_grant_dialog.dart';

class DevPanelScreen extends StatelessWidget {
  const DevPanelScreen({super.key});

  void _showStatus(BuildContext context, String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message), behavior: SnackBarBehavior.floating),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final cardColor = isDark ? AppColors.darkSurface : AppColors.lightSurface;

    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        appBar: AppBar(
          title: const Row(
            children: [
              Icon(Icons.admin_panel_settings_rounded, color: AppColors.primary),
              SizedBox(width: 8),
              Text('لوحة تحكم المطور'),
            ],
          ),
        ),
        body: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            // 1. إحصائيات سريعة
            Row(
              children: [
                _StatCard(label: 'المستخدمون', value: '—', icon: Icons.people_outline, color: AppColors.primary, cardColor: cardColor),
                const SizedBox(width: 10),
                _StatCard(label: 'القنوات', value: '—', icon: Icons.campaign_outlined, color: Colors.orange, cardColor: cardColor),
                const SizedBox(width: 10),
                _StatCard(label: 'البريميوم', value: '—', icon: Icons.star_rounded, color: AppColors.premiumPurple, cardColor: cardColor),
              ],
            ),
            const SizedBox(height: 20),

            // 2. الصلاحيات الخاصة (بريميوم + توثيق)
            _SectionHeader(title: 'إدارة المميز والتوثيق'),
            _DevActionTile(
              cardColor: cardColor,
              icon: Icons.star_rounded,
              iconColor: AppColors.premiumPurple,
              title: 'إهداء / تفعيل بريميوم',
              subtitle: 'لحساب، قناة، أو أورد (Ord) مع تحديد المدة',
              onTap: () => DevGrantDialog.show(
                context,
                actionType: GrantActionType.premium,
                onConfirm: (target, id, duration) {
                  _showStatus(context, 'تم تجهيز تفعيل البريميوم لـ $id ($duration)');
                },
              ),
            ),
            _DevActionTile(
              cardColor: cardColor,
              icon: Icons.verified,
              iconColor: AppColors.verifiedBlue,
              title: 'منح / سحب شارة التوثيق',
              subtitle: 'إدارة التوثيق الرسمي للحسابات والقنوات والأوردارات',
              onTap: () => DevGrantDialog.show(
                context,
                actionType: GrantActionType.verified,
                onConfirm: (target, id, _) {
                  _showStatus(context, 'تم تجهيز تحديث التوثيق لـ $id');
                },
              ),
            ),
            const SizedBox(height: 16),

            // 3. إدارة المستخدمين والأمان
            _SectionHeader(title: 'المستخدمون والأمان'),
            _DevActionTile(
              cardColor: cardColor,
              icon: Icons.person_search_rounded,
              iconColor: AppColors.primary,
              title: 'البحث عن مستخدم / إدارة حساب',
              subtitle: 'فحص الحساب، حظر/فك حظر، أو تصفير حد الأجهزة',
              onTap: () => _showStatus(context, 'سيتم ربطها بالسيرفر في المرحلة القادمة'),
            ),
            _DevActionTile(
              cardColor: cardColor,
              icon: Icons.broadcast_on_personal_rounded,
              iconColor: Colors.teal,
              title: 'رسالة عامة عبر قناة فكرت الرسمية',
              subtitle: 'نشر إشعار أو إعلان فوري لجميع المستخدمين',
              onTap: () => _showStatus(context, 'جاهز للربط مع قناة فكرت الرسمية'),
            ),
            const SizedBox(height: 16),

            // 4. التحديثات الهوائية والنظام
            _SectionHeader(title: 'النظام والتحديثات الهوائية (OTA)'),
            _DevActionTile(
              cardColor: cardColor,
              icon: Icons.system_update_rounded,
              iconColor: Colors.green,
              title: 'نشر تحديث جديد للتطبيق',
              subtitle: 'تحديد رقم الإصدار، إجباري/اختياري، و«ما الجديد»',
              onTap: () => _showStatus(context, 'جاهز للربط مع /api/update'),
            ),
            _DevActionTile(
              cardColor: cardColor,
              icon: Icons.backup_rounded,
              iconColor: Colors.amber,
              title: 'نسخة احتياطية فورية (Backup)',
              subtitle: 'حفظ قاعدة البيانات وسجلات السيرفر',
              onTap: () => _showStatus(context, 'سيتم تفعيلها مع السيرفر'),
            ),
            _DevActionTile(
              cardColor: cardColor,
              icon: Icons.cleaning_services_rounded,
              iconColor: Colors.redAccent,
              title: 'مسح الكاش والملفات المؤقتة',
              subtitle: 'تنظيف سريع لذاكرة التطبيق والسيرفر',
              onTap: () => _showStatus(context, 'تم تنظيف الكاش المحلي'),
            ),
          ],
        ),
      ),
    );
  }
}

class _SectionHeader extends StatelessWidget {
  final String title;
  const _SectionHeader({required this.title});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8, right: 4),
      child: Text(
        title,
        style: const TextStyle(fontSize: 13, fontWeight: FontWeight.bold, color: AppColors.primary),
      ),
    );
  }
}

class _StatCard extends StatelessWidget {
  final String label;
  final String value;
  final IconData icon;
  final Color color;
  final Color cardColor;

  const _StatCard({
    required this.label,
    required this.value,
    required this.icon,
    required this.color,
    required this.cardColor,
  });

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 8),
        decoration: BoxDecoration(
          color: cardColor,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: Colors.white10),
        ),
        child: Column(
          children: [
            Icon(icon, color: color, size: 22),
            const SizedBox(height: 6),
            Text(value, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 2),
            Text(label, style: const TextStyle(fontSize: 11, color: Colors.grey)),
          ],
        ),
      ),
    );
  }
}

class _DevActionTile extends StatelessWidget {
  final Color cardColor;
  final IconData icon;
  final Color iconColor;
  final String title;
  final String subtitle;
  final VoidCallback onTap;

  const _DevActionTile({
    required this.cardColor,
    required this.icon,
    required this.iconColor,
    required this.title,
    required this.subtitle,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      color: cardColor,
      margin: const EdgeInsets.only(bottom: 10),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
      child: ListTile(
        leading: CircleAvatar(
          backgroundColor: iconColor.withValues(alpha: 0.15),
          child: Icon(icon, color: iconColor),
        ),
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
        subtitle: Text(subtitle, style: const TextStyle(fontSize: 12)),
        trailing: const Icon(Icons.chevron_left_rounded),
        onTap: onTap,
      ),
    );
  }
}
