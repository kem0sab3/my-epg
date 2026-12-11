"""Builds sky-epg.xml.gz: a TV guide for every channel on Sky whose name starts with "Sky".
Uses the Sky guide code already in build_epg.py."""
import gzip, os, tempfile
import xml.etree.ElementTree as ET
import build_epg

# 4101/1 is Sky's HD channel list for London; the Sky-branded channels are the same in Scotland
SERVICES = "https://awk.epgsky.com/hawk/linear/services/4101/1"
LOGO = "https://d2n0069hmnqmmx.cloudfront.net/epgdata/1.0/newchanlogos/320/320/skychb{}.png"

def main():
    days = build_epg.read_settings().get("days_ahead", 7)
    found = {}
    for s in build_epg._get_json(SERVICES).get("services") or []:
        name, sid = (s.get("t") or "").strip(), str(s.get("sid") or "")
        if sid and name.lower().startswith("sky"):
            found[sid] = (name, str(s.get("c") or ""))
    if not found:
        raise SystemExit("No Sky channels found - keeping the old guide")

    with tempfile.TemporaryDirectory() as tmp:
        path = build_epg.grab_sky(list(found), days, os.path.join(tmp, "sky.xml"))
        tree = ET.parse(path)
    root = tree.getroot()
    if root.find("programme") is None:
        raise SystemExit("No listings downloaded - keeping the old guide")

    for ch in root.findall("channel"):
        sid = ch.get("id")[len("sky-"):]
        ch.find("display-name").text = found[sid][0]
        ET.SubElement(ch, "icon", src=LOGO.format(sid))

    with gzip.open("sky-epg.xml.gz", "wb") as f:
        tree.write(f, encoding="utf-8", xml_declaration=True)
    for sid, (name, number) in sorted(found.items(), key=lambda x: x[1][1]):
        print(f"{number:>4}  {name}  (sky-{sid})")

if __name__ == "__main__":
    main()
