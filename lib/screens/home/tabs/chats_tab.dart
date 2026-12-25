import 'package:flutter/material.dart';
import '../../../core/theme/app_colors.dart';
import '../../../widgets/verified_badge.dart';
import '../../chat/chat_screen.dart';

class ChatsTab extends StatefulWidget {
  const ChatsTab({super.key});

  @override
  State<ChatsTab> createState() => _ChatsTabState();
}

class _ChatsTabState extends State<ChatsTab> {
  bool _showTopTabs = true;
  int _selectedFolderIndex = 0;
  final List<String> _folders = ['الكل', 'خاص', 'مجموعات', 'قنوات', 'غير مقروء'];

  void _manageFolders() {
    final controller = TextEditingController();
    showDialog(
      context: context,
      builder: (_) => Directionality(
        textDirection: TextDirection.rtl,
        child: AlertDialog(
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
          title: const Text('تخصيص التبويبات العلوية'),
          content: StatefulBuilder(
            builder: (ctx, setDialogState) => Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                SwitchListTile(
                  title: const Text('إظهار التبويبات العلوية'),
                  value: _showTopTabs,
                  onChanged: (val) {
                    setState(() => _showTopTabs = val);
                    setDialogState(() {});
                  },
                ),
                const Divider(),
                Wrap(
                  spacing: 6,
                  runSpacing: 6,
                  children: _folders.map((folder) {
                    return Chip(
                      label: Text(folder),
                      onDeleted: _folders.length > 1
                          ? () {
                              setState(() {
                                _folders.remove(folder);
                                if (_selectedFolderIndex >= _folders.length) {
                                  _selectedFolderIndex = 0;
                                }
                              });
                              setDialogState(() {});
                            }
                          : null,
                    );
                  }).toList(),
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: controller,
                  decoration: InputDecoration(
                    labelText: 'اسم تبويب جديد',
                    border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                    suffixIcon: IconButton(
                      icon: const Icon(Icons.add_circle_rounded, color: AppColors.primary),
                      onPressed: () {
                        final name = controller.text.trim();
                        if (name.isNotEmpty && !_folders.contains(name)) {
                          setState(() => _folders.add(name));
                          setDialogState(() {});
                          controller.clear();
                        }
                      },
                    ),
                  ),
                ),
              ],
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(),
              child: const Text('تم'),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    final chats = [
      {
        'title': 'قناة فكرت الرسمية',
        'subtitle': 'مرحباً بك في فكرت! هنا تُنشر التحديثات الرسمية.',
        'time': 'الآن',
        'verified': true,
        'isChannel': true,
        'icon': Icons.campaign_rounded,
      },
      {
        'title': 'OrdFather',
        'subtitle': 'أنشئ وأدر الـ Ords الخاصة بك بسهولة.',
        'time': 'الآن',
        'verified': true,
        'isChannel': false,
        'icon': Icons.smart_toy_rounded,
      },
    ];

    return Column(
      children: [
        if (_showTopTabs)
          SizedBox(
            height: 46,
            child: ListView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              children: [
                ...List.generate(_folders.length, (i) {
                  final selected = _selectedFolderIndex == i;
                  return Padding(
                    padding: const EdgeInsets.only(left: 8),
                    child: ChoiceChip(
                      label: Text(_folders[i]),
                      selected: selected,
                      selectedColor: AppColors.primary,
                      labelStyle: TextStyle(
                        color: selected ? Colors.white : (isDark ? Colors.white70 : Colors.black87),
                        fontSize: 13,
                        fontWeight: selected ? FontWeight.bold : FontWeight.normal,
                      ),
                      onSelected: (_) => setState(() => _selectedFolderIndex = i),
                    ),
                  );
                }),
                ActionChip(
                  avatar: const Icon(Icons.tune_rounded, size: 16),
                  label: const Text('تخصيص'),
                  onPressed: _manageFolders,
                ),
              ],
            ),
          )
        else
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton.icon(
              onPressed: _manageFolders,
              icon: const Icon(Icons.tune_rounded, size: 16),
              label: const Text('إظهار التبويبات'),
            ),
          ),
        Expanded(
          child: ListView.separated(
            padding: const EdgeInsets.only(bottom: 100),
            itemCount: chats.length,
            separatorBuilder: (_, __) => const Divider(height: 1, indent: 72),
            itemBuilder: (context, index) {
              final chat = chats[index];
              final isVerified = chat['verified'] == true;
              return ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
                leading: CircleAvatar(
                  radius: 26,
                  backgroundColor: AppColors.primary.withValues(alpha: 0.18),
                  child: Icon(chat['icon'] as IconData, color: AppColors.primary),
                ),
                title: Row(
                  children: [
                    Flexible(
                      child: Text(
                        chat['title'] as String,
                        style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15),
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                    if (isVerified) ...[
                      const SizedBox(width: 5),
                      const VerifiedBadge(size: 16),
                    ],
                  ],
                ),
                subtitle: Text(
                  chat['subtitle'] as String,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(fontSize: 13),
                ),
                trailing: Text(
                  chat['time'] as String,
                  style: const TextStyle(fontSize: 11, color: Colors.grey),
                ),
                onTap: () {
                  Navigator.of(context).push(
                    MaterialPageRoute(
                      builder: (_) => ChatScreen(
                        title: chat['title'] as String,
                        isVerified: isVerified,
                      ),
                    ),
                  );
                },
              );
            },
          ),
        ),
      ],
    );
  }
}
