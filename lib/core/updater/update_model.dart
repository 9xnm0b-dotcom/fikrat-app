class UpdateInfo {
  final String installedVersion;
  final String latestVersion;
  final String downloadSize;
  final List<String> changelog;
  final String downloadUrl;
  final bool isMandatory;

  const UpdateInfo({
    required this.installedVersion,
    required this.latestVersion,
    required this.downloadSize,
    required this.changelog,
    required this.downloadUrl,
    this.isMandatory = false,
  });

  factory UpdateInfo.fromJson(Map<String, dynamic> json, String installedVersion) {
    return UpdateInfo(
      installedVersion: installedVersion,
      latestVersion: json['version'] ?? installedVersion,
      downloadSize: json['size'] ?? '—',
      changelog: List<String>.from(json['changelog'] ?? []),
      downloadUrl: json['url'] ?? '',
      isMandatory: json['mandatory'] ?? false,
    );
  }
}
