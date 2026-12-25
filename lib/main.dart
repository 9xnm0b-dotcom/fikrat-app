import 'package:flutter/material.dart';
import 'core/theme/app_theme.dart';
import 'core/theme/theme_controller.dart';
import 'core/updater/update_service.dart';
import 'core/updater/update_dialog.dart';
import 'screens/auth/login_screen.dart';
import 'screens/home/home_screen.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const FikratApp());
}

class FikratApp extends StatefulWidget {
  const FikratApp({super.key});

  @override
  State<FikratApp> createState() => _FikratAppState();
}

class _FikratAppState extends State<FikratApp> {
  final ThemeController _themeController = ThemeController();
  bool _isLoggedIn = false;
  bool _isDeveloper = true; // مؤقتاً للاختبار قبل ربط السيرفر

  @override
  void initState() {
    super.initState();
    _checkUpdatesLater();
  }

  Future<void> _checkUpdatesLater() async {
    final update = await UpdateService.checkForUpdate();
    if (update != null && mounted) {
      UpdateDialog.show(
        context,
        info: update,
        onUpdatePressed: () {
          UpdateService.downloadAndInstall(update, onProgress: (_) {});
        },
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<ThemeMode>(
      valueListenable: _themeController,
      builder: (_, themeMode, __) {
        return MaterialApp(
          title: 'فكرت',
          debugShowCheckedModeBanner: false,
          theme: AppTheme.lightTheme,
          darkTheme: AppTheme.darkTheme,
          themeMode: themeMode,
          home: _isLoggedIn
              ? HomeScreen(
                  themeController: _themeController,
                  isDeveloper: _isDeveloper,
                  onLogout: () => setState(() => _isLoggedIn = false),
                )
              : LoginScreen(
                  onLoginSuccess: () => setState(() => _isLoggedIn = true),
                ),
        );
      },
    );
  }
}
