import 'package:flutter/material.dart';
import '../core/theme/app_colors.dart';

class VerifiedBadge extends StatelessWidget {
  final double size;

  const VerifiedBadge({super.key, this.size = 16});

  @override
  Widget build(BuildContext context) {
    return Icon(
      Icons.verified,
      color: AppColors.verifiedBlue,
      size: size,
    );
  }
}
