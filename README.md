# Arr backup

Private backup of Phillip's media automation config on infinity, exported 25 December 2026.
API keys and passwords are REDACTED — restore values from the live config.xml files.

Contents per app (Sonarr, Radarr, Lidarr, Prowlarr): quality profiles, custom formats,
quality definitions, indexers, download clients, root folders, naming/media config.

Key settings baked in 25 Dec 2026:
- Fake/BLOCK custom formats score -10000 (were +5, preferring fakes)
- "Fake: executable" format blocks .exe/.scr/.bat/.msi etc in titles
- Radarr: CAM/TELESYNC/TELECINE/DVDSCR disabled; DV 8.1 > HDR10+ > HDR10,
  WEB/Bluray 2160p grouped so DV/HDR WEB beats SDR Bluray
- Sonarr 4K: DV > HDR preference, gentler scores; 1080p max size 80 MB/min
- Minimum seeders 5 on all indexers
- qBitrr (feramance/qbitrr, host network, LAN :6969): stalled 120min removal,
  re-search, AutoDelete non-playable, seeding removal ratio 2.0 / 14 days.
  Configure with qbitrr-configure.py (reads Arr API keys on infinity).
- lidarr-unsorted.py: daily 4:15am cron, moves albums stuck importFailed >24h
  to /media/Unsorted-Music and unmonitors them.
