import 'package:flutter/material.dart';
import '../../core/theme/app_colors.dart';

enum GrantActionType { premium, verified }
enum GrantTargetType { account, channel, ord }

class DevGrantDialog extends StatefulWidget {
  final GrantActionType actionType;
  final void Function(GrantTargetType target, String targetId, String duration) onConfirm;

  const DevGrantDialog({
    super.key,
    required this.actionType,
    required this.onConfirm,
  });

  static Future<void> show(
    BuildContext context, {
    required GrantActionType actionType,
    required void Function(GrantTargetType target, String targetId, String duration) onConfirm,
  }) {
    return showDialog(
      context: context,
      builder: (_) => DevGrantDialog(actionType: actionType, onConfirm: onConfirm),
    );
  }

  @override
  State<DevGrantDialog> createState() => _DevGrantDialogState();
}

class _DevGrantDialogState extends State<DevGrantDialog> {
  final _targetController = TextEditingController();
  GrantTargetType _targetType = GrantTargetType.account;
  String _duration = 'دائم';

  @override
  void dispose() {
    _targetController.dispose();
    super.dispose();
  }

  String _targetLabel(GrantTargetType type) {
    switch (type) {
      case GrantTargetType.account:
        return 'حساب';
      case GrantTargetType.channel:
        return 'قناة';
      case GrantTargetType.ord:
        return 'أورد (Ord)';
    }
  }

  @override
  Widget build(BuildContext context) {
    final isPremium = widget.actionType == GrantActionType.premium;
    final title = isPremium ? 'إهداء / تفعيل بريميوم' : 'منح / سحب التوثيق';
    final accentColor = isPremium ? AppColors.premiumPurple : AppColors.verifiedBlue;

    return Directionality(
      textDirection: TextDirection.rtl,
      child: AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
        title: Row(
          children: [
            Icon(isPremium ? Icons.star_rounded : Icons.verified, color: accentColor),
            const SizedBox(width: 8),
            Text(title, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
          ],
        ),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text('نوع الهدف:', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
              const SizedBox(height: 8),
              SegmentedButton<GrantTargetType>(
                segments: const [
                  ButtonSegment(value: GrantTargetType.account, label: Text('حساب')),
                  ButtonSegment(value: GrantTargetType.channel, label: Text('قناة')),
                  ButtonSegment(value: GrantTargetType.ord, label: Text('أورد')),
                ],
                selected: {_targetType},
                onSelectionChanged: (val) => setState(() => _targetType = val.first),
              ),
              const SizedBox(height: 14),
              TextField(
                controller: _targetController,
                decoration: InputDecoration(
                  labelText: 'اليوزر نيم أو ID الـ ${_targetLabel(_targetType)}',
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                ),
              ),
              if (isPremium) ...[
                const SizedBox(height: 14),
                const Text('مدة الاشتراك:', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
                const SizedBox(height: 8),
                DropdownButtonFormField<String>(
                  value: _duration,
                  decoration: InputDecoration(
                    border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                  ),
                  items: const [
                    DropdownMenuItem(value: 'شهر واحد', child: Text('شهر واحد')),
                    DropdownMenuItem(value: '3 أشهر', child: Text('3 أشهر')),
                    DropdownMenuItem(value: 'سنة كاملة', child: Text('سنة كاملة')),
                    DropdownMenuItem(value: 'دائم', child: Text('دائم (بدون انتهاء)')),
                  ],
                  onChanged: (v) => setState(() => _duration = v ?? 'دائم'),
                ),
              ],
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: const Text('إلغاء'),
          ),
          ElevatedButton(
            style: ElevatedButton.styleFrom(
              backgroundColor: accentColor,
              foregroundColor: Colors.white,
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
            ),
            onPressed: () {
              final id = _targetController.text.trim();
              if (id.isEmpty) return;
              Navigator.of(context).pop();
              widget.onConfirm(_targetType, id, _duration);
            },
            child: const Text('تنفيذ'),
          ),
        ],
      ),
    );
  }
}
