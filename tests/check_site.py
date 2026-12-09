"""Static invariants for the public training site; Python standard library only."""
from collections import Counter
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
GEM_URL = "https://gemini.google.com/customize/skills/d/1trtwrsFdttS8hysOqr8NTfcGOal5ypMb?usp=sharing"
CATEGORIES = [
    "Tadbir Urus", "Tiada Mandat", "Kesilapan / Isu Teknikal", "Kecuaian",
    "Pembaziran", "Pemborosan", "Penyelewengan / Ketirisan",
]
DOWNLOADS = ["Markah_Risiko_4x4.pdf", "Arahan_Skill_V8.txt", "Panduan_Analisis_UA_V8.md", "Contoh_Laporan_Sintetik_V8.txt"]


class Site(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.slides, self.copy_targets, self.urls = [], [], [], []
        self.text = []

    def handle_starttag(self, tag, attributes):
        a = dict(attributes)
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "section" and a.get("data-slide"):
            self.slides.append(a["data-slide"])
        if a.get("data-copy-target"):
            self.copy_targets.append(a["data-copy-target"])
        for name in ("href", "src"):
            if a.get(name):
                self.urls.append(a[name])

    def handle_data(self, text):
        self.text.append(text)


html = (ROOT / "index.html").read_text(encoding="utf-8")
p = Site()
p.feed(html)
assert p.slides == [str(n) for n in range(1, 14)], p.slides
assert not [k for k, v in Counter(p.ids).items() if v > 1], "Duplicate HTML IDs"
assert set(p.copy_targets) <= set(p.ids), "Missing clipboard target"
assert {"gem-link", "prompt-mula"} <= set(p.copy_targets)

text = unescape(" ".join(p.text))
for name in CATEGORIES:
    assert name in text, f"Category missing: {name}"
assert re.findall(r'<dt>(.*?)</dt>', html) == [f"K{i} — {name}" for i, name in enumerate(CATEGORIES, 1)], "Wrong category order"
for legacy in ("1gVfBexcoz7m6RuwtzZM26kSmME-b7gld", "13soyVBmExhzZiL88kbKawhKt1rzceJrF", "10xOZ5ybA6Eqc0A9xzykmgTHPl_rq9sBK", "/gems/edit/", "gemini.google.com/u/"):
    assert legacy not in html, f"Legacy or owner-only URL: {legacy}"
assert p.urls.count(GEM_URL) == 3, "Slide 1, 3 and 11 must open the shared V8 skill"
assert re.search(r'<pre\b[^>]*id="gem-link"[^>]*>' + re.escape(GEM_URL) + r'</pre>', html), "Copied skill URL differs"
assert re.search(r'<pre\b[^>]*id="prompt-mula"[^>]*>MULA</pre>', html)
assert "Custom Gemini V8: Analisis Laporan Audit" in text and "Buka Skill V8" in text
assert not re.search(r'<details\b[^>]*id="gem-downloads"[^>]*\bopen\b', html), "Optional downloads must start collapsed"
assert not re.search(r"Rendah\s*[:=(]?\s*1\s*[-–]\s*3\b", text), "Wrong Low band"
assert not re.search(r"Sederhana\s*[:=(]?\s*4\s*[-–]\s*8\b", text), "Wrong Moderate band"

for url in p.urls:
    if url.startswith(("http:", "https:", "mailto:", "tel:", "data:")):
        continue
    if url.startswith("#"):
        assert url[1:] in p.ids or url[1:].isdigit(), f"Unknown anchor: {url}"
        continue
    path = url.split("#")[0].split("?")[0]
    assert not path.startswith("/"), f"Project Pages needs relative path: {url}"
    assert (ROOT / path).is_file(), f"Missing local resource: {url}"

for name in DOWNLOADS:
    path = ROOT / "downloads" / name
    assert path.is_file() and path.stat().st_size > 100
    assert f"downloads/{name}" in p.urls, f"Download not linked: {name}"
    if path.suffix == ".pdf":
        assert path.read_bytes().startswith(b"%PDF-"), "Invalid risk PDF"

arahan = (ROOT / "downloads/Arahan_Skill_V8.txt").read_text(encoding="utf-8")
panduan = (ROOT / "downloads/Panduan_Analisis_UA_V8.md").read_text(encoding="utf-8")
for category in CATEGORIES:
    assert category in arahan or category.replace(" / ", " / ") in arahan, f"Arahan: missing {category}"
    assert category in panduan, f"Panduan: missing {category}"
assert arahan.count("LANGKAH ") >= 5 and "daripada 5" in arahan, "Five guided steps"
for must in ("Rujukan", "PU[n]-[KOD]-[NN]", "TERUSKAN", "MULA", "Semakan Automatik", "SEPARA — belum lengkap", "Kemungkinan x Impak"):
    assert must in arahan, f"Arahan V8 missing: {must}"
assert "1–4 Rendah | 5–8 Sederhana | 9–12 Tinggi | 13–16 Kritikal" in arahan
image = json.loads(re.search(r"```json\n(.*?)\n```", panduan, re.S).group(1))
assert [c["kod"] for c in image["taburan_7_kategori"]] == [f"K{i}" for i in range(1, 8)]
assert image["nisbah"] == "16:9" and "fokus_pengurusan" in image
assert "UJIAN SINTETIK" in (ROOT / "downloads/Contoh_Laporan_Sintetik_V8.txt").read_text(encoding="utf-8")

sections = {int(n): body for n, body in re.findall(r'<section\b[^>]*data-slide="(\d+)"[^>]*>(.*?)</section>', html, re.S)}
assert 'class="two-col"' in sections[3]
assert "Custom Gemini langkah demi langkah" in sections[2]
structure = re.search(r'<table[^>]*id="report-structure".*?</table>', html, re.S).group()
assert structure.count("<tr>") == 6, "Header + five guided steps"
template_url = "https://docs.google.com/presentation/d/1qAY56GkkvYxQsKS5fhZaSlzfs1uqvOBn/edit?usp=sharing&ouid=105726279532383248637&rtpof=true&sd=true"
assert template_url in p.urls and "Templat asal ialah rujukan susun atur" in sections[10]
assert "Buat rumusan visual menggunakan Gemini Image" in sections[9] and "sembang Gemini baharu" in sections[9]
assert "sedia dimasukkan ke templat slaid" in sections[1]
assert "templat slaid" in sections[11] and "imej rumusan" in sections[11]
readme = (ROOT / "README.md").read_text(encoding="utf-8")
assert GEM_URL in readme

workflow = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
assert "path: _site" in workflow and "include-hidden-files: true" not in workflow
for name in DOWNLOADS:
    assert name in workflow, f"Download omitted from deployment: {name}"

print(f"PASS: {len(p.slides)} slides; {len(p.ids)} unique IDs; {len(p.copy_targets)} clipboard controls")
print("PASS: V8 skill link, MULA prompt, five guided steps, K1–K7 order and risk bands")
print("PASS: V8 downloads, valid image JSON template and allowlisted Pages artifact")
