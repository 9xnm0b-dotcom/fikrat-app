import 'package:flutter/material.dart';
import '../../core/theme/app_colors.dart';
import '../../core/theme/theme_controller.dart';
import '../../widgets/floating_capsule.dart';
import '../developer/dev_panel_screen.dart';
import 'tabs/chats_tab.dart';
import 'tabs/contacts_tab.dart';
import 'tabs/settings_tab.dart';
import 'tabs/profile_tab.dart';

class HomeScreen extends StatefulWidget {
  final ThemeController themeController;
  final VoidCallback onLogout;
  final bool isDeveloper;

  const HomeScreen({
    super.key,
    required this.themeController,
    required this.onLogout,
    this.isDeveloper = false,
  });

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  // الترتيب من اليسار لليمين: 0 المحادثات، 1 جهات الاتصال، 2 الإعدادات، 3 الحساب
  int _currentIndex = 0;

  @override
  Widget build(BuildContext context) {
    final pages = [
      const ChatsTab(),
      const ContactsTab(),
      SettingsTab(
        themeController: widget.themeController,
        onLogout: widget.onLogout,
        onOpenProfile: () => setState(() => _currentIndex = 3),
      ),
      ProfileTab(isDeveloper: widget.isDeveloper),
    ];

    final titles = ['فكرت', 'جهات الاتصال', 'الإعدادات', 'الحساب'];

    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        appBar: AppBar(
          title: Text(titles[_currentIndex], style: const TextStyle(fontWeight: FontWeight.bold)),
          actions: [
            if (_currentIndex == 0)
              IconButton(
                icon: const Icon(Icons.search_rounded),
                onPressed: () {},
              ),
          ],
        ),
        drawer: Drawer(
          child: SafeArea(
            child: Column(
              children: [
                const Padding(
                  padding: EdgeInsets.all(20),
                  child: Row(
                    children: [
                      Icon(Icons.bolt_rounded, color: AppColors.primary, size: 32),
                      SizedBox(width: 8),
                      Text('فكرت', style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
                    ],
                  ),
                ),
                const Divider(height: 1),
                ListTile(
                  leading: const Icon(Icons.bookmark_rounded, color: AppColors.primary),
                  title: const Text('الرسائل المحفوظة'),
                  onTap: () => Navigator.of(context).pop(),
                ),
                // قسم المطور يظهر حصرياً لحساب المطور (id == 1)
                if (widget.isDeveloper) ...[
                  const Divider(height: 1),
                  ListTile(
                    leading: const Icon(Icons.admin_panel_settings_rounded, color: AppColors.premiumPurple),
                    title: const Text('لوحة تحكم المطور'),
                    subtitle: const Text('بريميوم، توثيق، تحديثات، أمان'),
                    onTap: () {
                      Navigator.of(context).pop();
                      Navigator.of(context).push(
                        MaterialPageRoute(builder: (_) => const DevPanelScreen()),
                      );
                    },
                  ),
                ],
              ],
            ),
          ),
        ),
        body: Stack(
          children: [
            IndexedStack(
              index: _currentIndex,
              children: pages,
            ),
            // شريط التبويبات الكبسولي العائم (أسفل الشاشة) — من اليسار لليمين
            Positioned(
              left: 16,
              right: 16,
              bottom: 18,
              child: Directionality(
                textDirection: TextDirection.ltr,
                child: FloatingCapsule(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceAround,
                    children: [
                      _NavItem(
                        icon: Icons.chat_bubble_rounded,
                        label: 'المحادثات',
                        selected: _currentIndex == 0,
                        onTap: () => setState(() => _currentIndex = 0),
                      ),
                      _NavItem(
                        icon: Icons.people_alt_rounded,
                        label: 'جهات الاتصال',
                        selected: _currentIndex == 1,
                        onTap: () => setState(() => _currentIndex = 1),
                      ),
                      _NavItem(
                        icon: Icons.settings_rounded,
                        label: 'الإعدادات',
                        selected: _currentIndex == 2,
                        onTap: () => setState(() => _currentIndex = 2),
                      ),
                      _NavItem(
                        icon: Icons.person_rounded,
                        label: 'الحساب',
                        selected: _currentIndex == 3,
                        onTap: () => setState(() => _currentIndex = 3),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ],
        ),
        floatingActionButton: _currentIndex == 0
            ? Padding(
                padding: const EdgeInsets.only(bottom: 72),
                child: FloatingActionButton(
                  backgroundColor: AppColors.primary,
                  foregroundColor: Colors.white,
                  onPressed: () {},
                  child: const Icon(Icons.edit_rounded),
                ),
              )
            : null,
      ),
    );
  }
}

class _NavItem extends StatelessWidget {
  final IconData icon;
  final String label;
  final bool selected;
  final VoidCallback onTap;

  const _NavItem({
    required this.icon,
    required this.label,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final color = selected ? AppColors.primary : Colors.grey;
    return InkWell(
      borderRadius: BorderRadius.circular(20),
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, color: color, size: 22),
            const SizedBox(height: 2),
            Text(
              label,
              style: TextStyle(
                color: color,
                fontSize: 10,
                fontWeight: selected ? FontWeight.bold : FontWeight.normal,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
