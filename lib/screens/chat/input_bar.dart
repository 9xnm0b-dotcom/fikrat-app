import 'package:flutter/material.dart';
import '../../core/theme/app_colors.dart';

class ChatInputBar extends StatefulWidget {
  final TextEditingController controller;
  final VoidCallback onSendText;
  final VoidCallback onSendVoice;
  final void Function(String type) onAttach;

  const ChatInputBar({
    super.key,
    required this.controller,
    required this.onSendText,
    required this.onSendVoice,
    required this.onAttach,
  });

  @override
  State<ChatInputBar> createState() => _ChatInputBarState();
}

class _ChatInputBarState extends State<ChatInputBar> {
  bool _hasText = false;
  bool _isRecording = false;

  @override
  void initState() {
    super.initState();
    widget.controller.addListener(_onTextChanged);
  }

  void _onTextChanged() {
    final has = widget.controller.text.trim().isNotEmpty;
    if (has != _hasText) setState(() => _hasText = has);
  }

  @override
  void dispose() {
    widget.controller.removeListener(_onTextChanged);
    super.dispose();
  }

  void _openAttachments() {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (_) => Directionality(
        textDirection: TextDirection.rtl,
        child: SafeArea(
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 16, horizontal: 12),
            child: Wrap(
              alignment: WrapAlignment.spaceAround,
              spacing: 12,
              runSpacing: 16,
              children: [
                _AttachOption(
                  icon: Icons.photo_library_rounded,
                  label: 'صورة / فيديو',
                  color: Colors.blueAccent,
                  onTap: () {
                    Navigator.pop(context);
                    widget.onAttach('media');
                  },
                ),
                _AttachOption(
                  icon: Icons.insert_drive_file_rounded,
                  label: 'ملف',
                  color: Colors.orange,
                  onTap: () {
                    Navigator.pop(context);
                    widget.onAttach('file');
                  },
                ),
                _AttachOption(
                  icon: Icons.audiotrack_rounded,
                  label: 'ملف صوتي',
                  color: Colors.purple,
                  onTap: () {
                    Navigator.pop(context);
                    widget.onAttach('audio');
                  },
                ),
                _AttachOption(
                  icon: Icons.location_on_rounded,
                  label: 'موقع',
                  color: Colors.green,
                  onTap: () {
                    Navigator.pop(context);
                    widget.onAttach('location');
                  },
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final bgColor = isDark ? AppColors.darkCapsule : AppColors.lightCapsule;

    return SafeArea(
      top: false,
      child: Padding(
        padding: const EdgeInsets.fromLTRB(10, 6, 10, 8),
        child: Row(
          children: [
            Expanded(
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 6),
                decoration: BoxDecoration(
                  color: bgColor,
                  borderRadius: BorderRadius.circular(28),
                  border: Border.all(color: isDark ? Colors.white10 : Colors.black12),
                ),
                child: Row(
                  children: [
                    IconButton(
                      icon: const Icon(Icons.attach_file_rounded, color: Colors.grey),
                      onPressed: _openAttachments,
                    ),
                    Expanded(
                      child: _isRecording
                          ? const Text(
                              'جاري التسجيل الصوتي... ارفع إصبعك للإرسال',
                              style: TextStyle(color: Colors.redAccent, fontSize: 12),
                            )
                          : TextField(
                              controller: widget.controller,
                              maxLines: 4,
                              minLines: 1,
                              decoration: const InputDecoration(
                                hintText: 'اكتب رسالة...',
                                border: InputBorder.none,
                              ),
                            ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(width: 8),
            // زر ديناميكي: إرسال عند الكتابة، مايك تفاعلي بالضغط المستمر عند الفراغ
            GestureDetector(
              onTap: _hasText ? widget.onSendText : null,
              onLongPressStart: _hasText ? null : (_) => setState(() => _isRecording = true),
              onLongPressEnd: _hasText
                  ? null
                  : (_) {
                      setState(() => _isRecording = false);
                      widget.onSendVoice();
                    },
              child: CircleAvatar(
                radius: 24,
                backgroundColor: _isRecording ? Colors.redAccent : AppColors.primary,
                child: Icon(
                  _hasText ? Icons.send_rounded : Icons.mic_rounded,
                  color: Colors.white,
                  size: 22,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _AttachOption extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;
  final VoidCallback onTap;

  const _AttachOption({
    required this.icon,
    required this.label,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      borderRadius: BorderRadius.circular(14),
      onTap: onTap,
      child: SizedBox(
        width: 78,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            CircleAvatar(
              radius: 24,
              backgroundColor: color.withValues(alpha: 0.16),
              child: Icon(icon, color: color, size: 24),
            ),
            const SizedBox(height: 6),
            Text(label, style: const TextStyle(fontSize: 11), textAlign: TextAlign.center),
          ],
        ),
      ),
    );
  }
}
