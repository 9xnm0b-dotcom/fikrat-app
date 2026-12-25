import 'package:flutter/material.dart';
import '../../core/theme/app_colors.dart';

enum ReadReceiptStage { sending, sent, read }

class ChatMessage {
  final String id;
  String text;
  final String time;
  final bool isMe;
  final bool isVoice;
  final String? attachmentType;
  ReadReceiptStage receipt;
  String? replyTo;
  bool isPinned;
  final List<String> reactions;

  ChatMessage({
    required this.id,
    required this.text,
    required this.time,
    required this.isMe,
    this.isVoice = false,
    this.attachmentType,
    this.receipt = ReadReceiptStage.read,
    this.replyTo,
    this.isPinned = false,
    List<String>? reactions,
  }) : reactions = reactions ?? [];
}

class MessageBubble extends StatelessWidget {
  final ChatMessage message;
  final VoidCallback onLongPress;

  const MessageBubble({
    super.key,
    required this.message,
    required this.onLongPress,
  });

  Widget _buildReceiptIcon() {
    switch (message.receipt) {
      case ReadReceiptStage.sending:
        return const Icon(Icons.access_time_rounded, size: 13, color: Colors.white70);
      case ReadReceiptStage.sent:
        return const Icon(Icons.done_rounded, size: 14, color: Colors.white70);
      case ReadReceiptStage.read:
        return const Icon(Icons.done_all_rounded, size: 14, color: Colors.lightBlueAccent);
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final bubbleColor = message.isMe
        ? AppColors.primaryDark
        : (isDark ? AppColors.darkSurface : AppColors.lightSurface);
    final textColor = message.isMe ? Colors.white : (isDark ? Colors.white : AppColors.lightText);

    return Align(
      alignment: message.isMe ? Alignment.centerRight : Alignment.centerLeft,
      child: GestureDetector(
        onLongPress: onLongPress,
        child: Container(
          margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
          constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * 0.78),
          decoration: BoxDecoration(
            color: bubbleColor,
            borderRadius: BorderRadius.only(
              topLeft: const Radius.circular(16),
              topRight: const Radius.circular(16),
              bottomLeft: Radius.circular(message.isMe ? 16 : 4),
              bottomRight: Radius.circular(message.isMe ? 4 : 16),
            ),
            boxShadow: [
              BoxShadow(
                color: Colors.black.withValues(alpha: isDark ? 0.25 : 0.06),
                blurRadius: 6,
                offset: const Offset(0, 2),
              ),
            ],
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              if (message.replyTo != null)
                Container(
                  margin: const EdgeInsets.only(bottom: 6),
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: Colors.black.withValues(alpha: 0.15),
                    borderRadius: BorderRadius.circular(8),
                    border: const Border(right: BorderSide(color: Colors.white70, width: 3)),
                  ),
                  child: Text(
                    message.replyTo!,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(fontSize: 11, color: textColor.withValues(alpha: 0.85)),
                  ),
                ),
              if (message.isVoice)
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(Icons.play_arrow_rounded, color: textColor, size: 22),
                    const SizedBox(width: 4),
                    Text('رسالة صوتية', style: TextStyle(color: textColor, fontSize: 13)),
                  ],
                )
              else
                Text(message.text, style: TextStyle(color: textColor, fontSize: 14, height: 1.35)),
              const SizedBox(height: 4),
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (message.isPinned)
                    Padding(
                      padding: const EdgeInsets.only(left: 4),
                      child: Icon(Icons.push_pin_rounded, size: 11, color: textColor.withValues(alpha: 0.7)),
                    ),
                  Text(
                    message.time,
                    style: TextStyle(fontSize: 10, color: textColor.withValues(alpha: 0.7)),
                  ),
                  if (message.isMe) ...[
                    const SizedBox(width: 4),
                    _buildReceiptIcon(),
                  ],
                ],
              ),
              if (message.reactions.isNotEmpty) ...[
                const SizedBox(height: 4),
                Wrap(
                  spacing: 4,
                  children: message.reactions
                      .map((e) => Container(
                            padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                            decoration: BoxDecoration(
                              color: Colors.black.withValues(alpha: 0.18),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Text(e, style: const TextStyle(fontSize: 11)),
                          ))
                      .toList(),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
