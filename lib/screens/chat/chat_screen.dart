import 'package:flutter/material.dart';
import '../../core/theme/app_colors.dart';
import 'chat_header.dart';
import 'input_bar.dart';
import 'message_bubble.dart';

class ChatScreen extends StatefulWidget {
  final String title;
  final bool isVerified;

  const ChatScreen({
    super.key,
    required this.title,
    this.isVerified = false,
  });

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final _textController = TextEditingController();
  final List<ChatMessage> _messages = [];
  String? _replyPreview;

  @override
  void initState() {
    super.initState();
    _messages.add(
      ChatMessage(
        id: '1',
        text: 'مرحباً بك في ${widget.title}',
        time: 'الآن',
        isMe: false,
      ),
    );
  }

  @override
  void dispose() {
    _textController.dispose();
    super.dispose();
  }

  void _sendText() {
    final text = _textController.text.trim();
    if (text.isEmpty) return;
    setState(() {
      _messages.add(
        ChatMessage(
          id: DateTime.now().millisecondsSinceEpoch.toString(),
          text: text,
          time: 'الآن',
          isMe: true,
          receipt: ReadReceiptStage.sent,
          replyTo: _replyPreview,
        ),
      );
      _textController.clear();
      _replyPreview = null;
    });
  }

  void _sendVoice() {
    setState(() {
      _messages.add(
        ChatMessage(
          id: DateTime.now().millisecondsSinceEpoch.toString(),
          text: 'رسالة صوتية',
          time: 'الآن',
          isMe: true,
          isVoice: true,
          receipt: ReadReceiptStage.sent,
        ),
      );
    });
  }

  void _showMessageActions(ChatMessage msg) {
    final emojis = ['👍', '❤️', '🔥', '😂', '😮', '😢'];
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (_) => Directionality(
        textDirection: TextDirection.rtl,
        child: SafeArea(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 12),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: emojis
                      .map((e) => InkWell(
                            borderRadius: BorderRadius.circular(20),
                            onTap: () {
                              setState(() {
                                if (!msg.reactions.contains(e)) msg.reactions.add(e);
                              });
                              Navigator.pop(context);
                            },
                            child: Padding(
                              padding: const EdgeInsets.all(6),
                              child: Text(e, style: const TextStyle(fontSize: 22)),
                            ),
                          ))
                      .toList(),
                ),
              ),
              const Divider(height: 1),
              ListTile(
                leading: const Icon(Icons.reply_rounded),
                title: const Text('رد'),
                onTap: () {
                  setState(() => _replyPreview = msg.text);
                  Navigator.pop(context);
                },
              ),
              ListTile(
                leading: const Icon(Icons.forward_rounded),
                title: const Text('توجيه'),
                onTap: () => Navigator.pop(context),
              ),
              ListTile(
                leading: const Icon(Icons.push_pin_rounded),
                title: Text(msg.isPinned ? 'إلغاء التثبيت' : 'تثبيت الرسالة'),
                onTap: () {
                  setState(() => msg.isPinned = !msg.isPinned);
                  Navigator.pop(context);
                },
              ),
              if (msg.isMe && !msg.isVoice)
                ListTile(
                  leading: const Icon(Icons.edit_rounded),
                  title: const Text('تعديل'),
                  onTap: () {
                    _textController.text = msg.text;
                    Navigator.pop(context);
                  },
                ),
              if (msg.isMe)
                ListTile(
                  leading: const Icon(Icons.delete_rounded, color: Colors.redAccent),
                  title: const Text('حذف', style: TextStyle(color: Colors.redAccent)),
                  onTap: () {
                    setState(() => _messages.remove(msg));
                    Navigator.pop(context);
                  },
                ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final pinnedMsg = _messages.where((m) => m.isPinned).toList();

    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        body: SafeArea(
          child: Column(
            children: [
              ChatHeader(
                title: widget.title,
                isVerified: widget.isVerified,
                onBack: () => Navigator.of(context).pop(),
                onMore: () {},
              ),
              if (pinnedMsg.isNotEmpty)
                Container(
                  width: double.infinity,
                  margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 2),
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  decoration: BoxDecoration(
                    color: AppColors.primary.withValues(alpha: 0.14),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Row(
                    children: [
                      const Icon(Icons.push_pin_rounded, size: 14, color: AppColors.primary),
                      const SizedBox(width: 6),
                      Expanded(
                        child: Text(
                          pinnedMsg.last.text,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(fontSize: 12),
                        ),
                      ),
                    ],
                  ),
                ),
              Expanded(
                child: ListView.builder(
                  padding: const EdgeInsets.symmetric(vertical: 8),
                  itemCount: _messages.length,
                  itemBuilder: (_, i) {
                    final msg = _messages[i];
                    return MessageBubble(
                      message: msg,
                      onLongPress: () => _showMessageActions(msg),
                    );
                  },
                ),
              ),
              if (_replyPreview != null)
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
                  color: AppColors.primary.withValues(alpha: 0.1),
                  child: Row(
                    children: [
                      const Icon(Icons.reply_rounded, size: 16, color: AppColors.primary),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          _replyPreview!,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(fontSize: 12),
                        ),
                      ),
                      IconButton(
                        icon: const Icon(Icons.close_rounded, size: 16),
                        onPressed: () => setState(() => _replyPreview = null),
                      ),
                    ],
                  ),
                ),
              ChatInputBar(
                controller: _textController,
                onSendText: _sendText,
                onSendVoice: _sendVoice,
                onAttach: (type) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(content: Text('سيتم فتح اختيار $type وإرسال الملف الحقيقي عند ربط السيرفر')),
                  );
                },
              ),
            ],
          ),
        ),
      ),
    );
  }
}
