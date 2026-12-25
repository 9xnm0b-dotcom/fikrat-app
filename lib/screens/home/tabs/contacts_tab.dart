import 'package:flutter/material.dart';
import '../../../core/theme/app_colors.dart';

class ContactsTab extends StatelessWidget {
  const ContactsTab({super.key});

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 100),
      children: [
        ListTile(
          leading: const CircleAvatar(
            backgroundColor: AppColors.primary,
            child: Icon(Icons.person_add_rounded, color: Colors.white),
          ),
          title: const Text('إضافة جهة اتصال جديدة', style: TextStyle(fontWeight: FontWeight.w600)),
          onTap: () {},
        ),
        const Divider(),
        const Padding(
          padding: EdgeInsets.symmetric(vertical: 48),
          child: Center(
            child: Text(
              'لا توجد جهات اتصال بعد.\nابدأ بالبحث عن أصدقائك عبر اليوزر نيم.',
              textAlign: TextAlign.center,
              style: TextStyle(color: Colors.grey, height: 1.6),
            ),
          ),
        ),
      ],
    );
  }
}
