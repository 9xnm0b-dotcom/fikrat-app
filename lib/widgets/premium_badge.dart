import 'package:flutter/material.dart';
import '../core/theme/app_colors.dart';

class PremiumBadge extends StatelessWidget {
  final double size;

  const PremiumBadge({super.key, this.size = 16});

  @override
  Widget build(BuildContext context) {
    return Icon(
      Icons.star_rounded,
      color: AppColors.premiumPurple,
      size: size,
    );
  }
}
