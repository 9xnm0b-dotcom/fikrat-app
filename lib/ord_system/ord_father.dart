import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../core/theme/app_colors.dart';
import '../widgets/verified_badge.dart';
import '../widgets/premium_badge.dart';
import 'ord_models.dart';

class OrdFatherScreen extends StatefulWidget {
  const OrdFatherScreen({super.key});

  @override
  State<OrdFatherScreen> createState() => _OrdFatherScreenState();
}

class _OrdFatherScreenState extends State<OrdFatherScreen> {
  final List<OrdBot> _myOrds = [];

  void _createNewOrd() {
    final nameCtrl = TextEditingController();
    final userCtrl = TextEditingController();

    showDialog(
      context: context,
      builder: (_) => Directionality(
        textDirection: TextDirection.rtl,
        child: AlertDialog(
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
          title: const Text('إنشاء أورد جديد (/neword)'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: nameCtrl,
                decoration: InputDecoration(
                  labelText: 'اسم الأورد',
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                ),
              ),
              const SizedBox(height: 12),
              TextField(
                controller: userCtrl,
                decoration: InputDecoration(
                  labelText: 'اليوزر نيم (مثال: my_helper_ord)',
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                ),
              ),
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(),
              child: const Text('إلغاء'),
            ),
            ElevatedButton(
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.primary,
                foregroundColor: Colors.white,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              ),
              onPressed: () {
                final name = nameCtrl.text.trim();
                final username = userCtrl.text.trim();
                if (name.isEmpty || username.isEmpty) return;

                final ts = DateTime.now().millisecondsSinceEpoch;
                setState(() {
                  _myOrds.add(
                    OrdBot(
                      id: '$ts',
                      name: name,
                      username: username.startsWith('@') ? username : '@$username',
                      token: 'ORD-$ts-SECRET',
                    ),
                  );
                });
                Navigator.of(context).pop();
              },
              child: const Text('إنشاء'),
            ),
          ],
        ),
      ),
    );
  }

  void _copyToken(String token) {
    Clipboard.setData(ClipboardData(text: token));
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('تم نسخ التوكن بنجاح'), behavior: SnackBarBehavior.floating),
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
              Icon(Icons.smart_toy_rounded, color: AppColors.primary),
              SizedBox(width: 8),
              Text('OrdFather'),
              SizedBox(width: 5),
              VerifiedBadge(size: 16),
            ],
          ),
        ),
        body: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Card(
              color: cardColor,
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    const Text(
                      'مرحباً بك في OrdFather',
                      style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 6),
                    const Text(
                      'يمكنك هنا إنشاء وإدارة الأوردارات الخاصة بك وتوليد التوكنات الخاصة بها تماماً مثل BotFather.',
                      style: TextStyle(fontSize: 13, color: Colors.grey, height: 1.5),
                    ),
                    const SizedBox(height: 12),
                    ElevatedButton.icon(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.primary,
                        foregroundColor: Colors.white,
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                      ),
                      onPressed: _createNewOrd,
                      icon: const Icon(Icons.add_rounded),
                      label: const Text('/neword — إنشاء أورد جديد'),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 18),
            const Text(
              'أورداتي (/myords)',
              style: TextStyle(fontSize: 14, fontWeight: FontWeight.bold, color: AppColors.primary),
            ),
            const SizedBox(height: 10),
            if (_myOrds.isEmpty)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 32),
                child: Center(
                  child: Text('لا توجد أوردات بعد. اضغط على إنشاء أورد جديد.', style: TextStyle(color: Colors.grey)),
                ),
              )
            else
              ..._myOrds.map((ord) => Card(
                    color: cardColor,
                    margin: const EdgeInsets.only(bottom: 10),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                    child: ListTile(
                      leading: CircleAvatar(
                        backgroundColor: AppColors.primary.withValues(alpha: 0.16),
                        child: const Icon(Icons.smart_toy_rounded, color: AppColors.primary),
                      ),
                      title: Row(
                        children: [
                          Text(ord.name, style: const TextStyle(fontWeight: FontWeight.bold)),
                          if (ord.isVerified) ...[const SizedBox(width: 4), const VerifiedBadge(size: 14)],
                          if (ord.isPremium) ...[const SizedBox(width: 4), const PremiumBadge(size: 14)],
                        ],
                      ),
                      subtitle: Text('${ord.username}\n${ord.token}', style: const TextStyle(fontSize: 11)),
                      isThreeLine: true,
                      trailing: IconButton(
                        icon: const Icon(Icons.copy_rounded, size: 18),
                        onPressed: () => _copyToken(ord.token),
                      ),
                    ),
                  )),
          ],
        ),
      ),
    );
  }
}
