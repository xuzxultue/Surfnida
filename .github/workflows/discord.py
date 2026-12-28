"""Posts a version's notes from CHANGELOG.md in the Discord channel: discord.py <version> [--dry]. The address comes from the secret DISCORD_WEBHOOK and is never printed."""
import sys, os, re, json, time, urllib.request, urllib.error
v = sys.argv[1]; dry = "--dry" in sys.argv; hook = os.environ.get("DISCORD_WEBHOOK", "").strip()
site = "https://github.com/xuzxultue/Surfnida"; icon = "https://raw.githubusercontent.com/xuzxultue/Surfnida/main/docs/icon.png"
if not re.fullmatch(r"\d+\.\d+(\.\d+)?", v): sys.exit("not a version")
if not hook and not dry: print("::warning::No DISCORD_WEBHOOK secret, nothing posted"); sys.exit(0)
m = re.search(r"(?ms)^## Beta " + re.escape(v) + r"[^\n]*\n(.*?)(?=^## |\Z)", open("CHANGELOG.md", encoding="utf8").read())
if not m: sys.exit("no notes for this version")
text = re.sub(r"\]\((?!https?:)([^)]+)\)", lambda k: f"]({site}/blob/main/{k[1]})", m[1].strip())
parts = [""] # whole blocks (a heading with its list) stay together where they fit, otherwise whole lines
for block in re.split(r"\n\s*\n(?=\*\*[^*\n]+\*\*\n)", text):
    if len(parts[-1]) + len(block) > 3800 and parts[-1]: parts.append("")
    for line in block.split("\n"):
        if len(parts[-1]) + len(line) > 3900: parts.append("")
        parts[-1] += line + "\n"
    parts[-1] += "\n"
for i, p in enumerate(parts):
    e = {"description": p.strip(), "color": 0x2BB3C0}
    if i == 0: e |= {"title": f"Surfnida Beta {v}", "url": f"{site}/releases/tag/v{v}"}
    if i == len(parts) - 1: e["description"] += f"\n\n**[Download]({site}/releases/latest)**"
    body = {"username": "Surfnida", "avatar_url": icon, "allowed_mentions": {"parse": []}, "embeds": [e]}
    if i == 0: body["content"] = f"🌊 **Surfnida Beta {v} is out!**"
    assert len(e["description"]) <= 4096
    if dry: print(f"--- part {i + 1} of {len(parts)}, {len(e['description'])} letters\n{e['description']}"); continue
    q = urllib.request.Request(hook, json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "Surfnida (github.com/xuzxultue/Surfnida, 1)"})
    try: urllib.request.urlopen(q, timeout=30).close()
    except urllib.error.HTTPError as x: sys.exit(f"Discord said {x.code}")
    except Exception as x: sys.exit("Discord could not be reached: " + type(x).__name__)
    print(f"part {i + 1} of {len(parts)} posted"); time.sleep(1.5)
