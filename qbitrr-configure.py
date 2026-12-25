import re, xml.etree.ElementTree as ET, pathlib
cfg = pathlib.Path.home() / "qbitrr/config/config.toml"
text = cfg.read_text()

def apikey(path):
    return ET.parse(path).getroot().findtext("ApiKey")

def set_in_section(text, section, key, value):
    # value is raw TOML
    pat = re.compile(r'(?ms)(^\[' + re.escape(section) + r'\]\n)(.*?)(?=^\[|\Z)')
    m = pat.search(text)
    if not m:
        raise SystemExit(f"section {section} not found")
    body = m.group(2)
    kpat = re.compile(r'(?m)^' + re.escape(key) + r'\s*=.*$')
    if kpat.search(body):
        body = kpat.sub(f"{key} = {value}", body, count=1)
    else:
        body = f"{key} = {value}\n" + body
    return text[:m.start(2)] + body + text[m.end(2):]

def q(s): return '"' + s + '"'

text = set_in_section(text, "Settings", "CompletedDownloadFolder", q("/completed_downloads"))
text = set_in_section(text, "Settings", "Tagless", "true")

text = set_in_section(text, "qBit", "Host", q("127.0.0.1"))
text = set_in_section(text, "qBit", "UserName", q("admin"))
# LocalHostAuth=false in qBittorrent, but container is not localhost; auth may be required.
# Keep placeholder password removed -> empty; will check logs and adjust if needed.
text = set_in_section(text, "qBit", "Password", q(""))

instances = [
    ("Sonarr-TV", "http://127.0.0.1:8989", apikey("/var/lib/sonarr/config.xml"), "tv-sonarr"),
    ("Radarr-1080", "http://127.0.0.1:7878", apikey("/var/lib/radarr/config.xml"), "radarr"),
    ("Lidarr-Music", "http://127.0.0.1:8686", apikey("/var/lib/lidarr/config.xml"), "lidarr"),
]
for name, uri, key, cat in instances:
    text = set_in_section(text, name, "Managed", "true")
    text = set_in_section(text, name, "URI", q(uri))
    text = set_in_section(text, name, "APIKey", q(key))
    text = set_in_section(text, name, "Category", q(cat))
    text = set_in_section(text, name, "ReSearch", "true")
    text = set_in_section(text, name, "RssSyncTimer", "15")
    text = set_in_section(text, name, "RefreshDownloadsTimer", "5")
    text = set_in_section(text, name + ".EntrySearch", "SearchMissing", "false")
    text = set_in_section(text, name + ".Torrent", "StalledDelay", "120")
    text = set_in_section(text, name + ".Torrent", "MaximumDeletablePercentage", "0.5")
    text = set_in_section(text, name + ".Torrent", "DoNotRemoveSlow", "true")
    text = set_in_section(text, name + ".Torrent", "IgnoreTorrentsYoungerThan", "3600")

for name in ["Sonarr-Anime", "Radarr-4K", "Readarr-Books"]:
    text = set_in_section(text, name, "Managed", "false")

cfg.write_text(text)
cfg.chmod(0o600)
print("configured, api keys written (not shown)")

# second pass: seeding removal policy (required for stalled cleanup to act)
text = cfg.read_text()
for name, *_ in instances:
    text = set_in_section(text, name + ".Torrent.SeedingMode", "RemoveTorrent", "3")
    text = set_in_section(text, name + ".Torrent.SeedingMode", "MaxUploadRatio", "2.0")
    text = set_in_section(text, name + ".Torrent.SeedingMode", "MaxSeedingTime", "1209600")
cfg.write_text(text); cfg.chmod(0o600)
print("seeding policy set")
