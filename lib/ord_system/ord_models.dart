class OrdBot {
  final String id;
  final String name;
  final String username;
  final String token;
  final bool isVerified;
  final bool isPremium;

  OrdBot({
    required this.id,
    required this.name,
    required this.username,
    required this.token,
    this.isVerified = false,
    this.isPremium = false,
  });
}
