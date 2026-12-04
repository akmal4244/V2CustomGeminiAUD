"""Jana semula slaid 12 (Status Analisis UA) daripada data/status-ua.json.

Guna:  python tools/jana_status.py
Kandungan antara penanda STATUS-UA:MULA dan STATUS-UA:TAMAT dalam index.html diganti sepenuhnya.
"""
from pathlib import Path
from urllib.parse import quote
import html
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data/status-ua.json").read_text(encoding="utf-8"))

SP = "https://mohegovmy-my.sharepoint.com"
A = "/personal/nurakmal_mohe_gov_my/Documents"
N = "/personal/natrah_ismail_mohe_gov_my/Documents/PENYELARAS & PENTADBIRAN"
UA = A + "/3. Akmal Analisis UA"
# Setiap UA mempunyai folder "<UA> - <SEKSYEN>" (cth. "UNIMAP - SP") dalam kategori 2, 3, 4 dan 6.
K1, KS, K2, K3, K4, K5 = (UA + "/1. Rujukan dan Panduan", UA + "/2. Laporan Audit Dalam UA (Sumber)",
                          UA + "/3. Analisis Custom Gemini (Akmal)", UA + "/4. Analisis Pasukan Seksyen",
                          UA + "/5. Slaid Pembentangan JKA", UA + "/6. Analisis Perolehan UA")
LIVE = N + "/14. UNIVERSITI AWAM/LAPORAN UA"
HZ = A + "/5. Akmal Dokumen Kerja/13. Pemantauan Kerja Encik Hazree"
e = html.escape


def od(path):
    """Pautan OneDrive yang memerlukan log masuk (jangan guna pautan kongsi ?e=)."""
    site = "/".join(path.split("/")[:3])
    return SP + site + "/_layouts/15/onedrive.aspx?id=" + quote(path, safe="/")


def lihat(path):
    """Buka fail Office dalam pemapar web OneDrive (PowerPoint Online); perlu log masuk."""
    site = "/".join(path.split("/")[:3])
    return SP + site + "/_layouts/15/Doc.aspx?sourcedoc=" + quote(path, safe="") + "&action=view"


def a(url, t):
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(t)}</a>'


def nil(t):
    return f'<span class="nil">{e(t)}</span>'


ST = DATA["status"]
# API status langsung (AuditMe). Laman cuba mengikut turutan; jika semua gagal, data statik di bawah kekal.
API = ["https://auditme.akmalmarvis.com/api/status-ua-awam.php",
       "https://uad.tail2fdc6c.ts.net/auditme/api/status-ua-awam.php"]
kira = {k: 0 for k in ST}
rows, cards, tiles = [], [], []
for sek in DATA["seksyen"]:
    sk = {k: 0 for k in ST}
    chips, fchips = [], []
    for u in sek["ua"]:
        st = u["status"]
        kira[st] += 1
        sk[st] += 1
        pas = u["pasukan"]
        fua = f'{u["ua"]} - {sek["kod"]}'
        pa_c = e(u["pa"]) + (" · " + a(od(KS + "/" + fua), "Laporan sumber") if u.get("sumber") else "")
        # Slaid dibuka terus dalam PowerPoint Online (perlu log masuk MOHE; bukan pautan kongsi ?e=).
        if pas and u.get("slaid"):
            pas_c = a(lihat(K3 + "/" + pas[0] + "/" + u["slaid"]), "Lihat slaid") + " · " + a(od(K3 + "/" + pas[0]), "Folder")
        else:
            pas_c = (a(od(K3 + "/" + pas[0]), "Folder") + " · " + a(od(LIVE + "/" + pas[1]), "Fail asal")) if pas else nil("Belum dikemukakan")
        gem_c = a(od(K2 + "/" + u["gem"]), "Folder analisis") if u["gem"] else nil("Tiada")
        per_c = a(od(K5 + "/" + fua), "Ada") if u["perolehan"] else nil("Tiada")
        lab, cls = ST[st]["label"], ST[st]["kelas"]
        chip = f'<span class="dot st-{cls}" aria-hidden="true"></span>{e(u["ua"])}<span class="sr-only"> – {e(lab)}</span>'
        chips.append(f'<li class="ua-chip" data-ua="{e(u["ua"])}">{chip}</li>')
        fchips.append(f'<span class="ua-chip" data-ua="{e(u["ua"])}">{chip}</span>')
        rows.append(
            f'<tr data-ua="{e(u["ua"])}" data-seksyen="{e(sek["kod"])}" data-status="{st}">'
            f'<td data-label="Seksyen"><span>{e(sek["kod"])}</span></td>'
            f'<th scope="row" data-label="UA"><span>{e(u["ua"])}</span></th>'
            f'<td data-label="Laporan PA 2025"><span>{pa_c}</span></td>'
            f'<td data-label="Slaid analisis pasukan"><span>{pas_c}</span></td>'
            f'<td data-label="Analisis AI (Akmal)"><span>{gem_c}</span></td>'
            f'<td data-label="Analisis perolehan"><span>{per_c}</span></td>'
            f'<td data-label="Status"><span><span class="st st-{cls}">{e(lab)}</span></span></td>'
            f'<td data-label="Tindakan seterusnya"><span>{e(u["tindakan"])}</span></td></tr>')
    siap = sk["S"] + sk["D"]
    jumlah = len(sek["ua"])
    sedia = f'<span data-sek-sedia="{e(sek["kod"])}">{siap}/{jumlah} slaid sedia</span>'
    cards.append(
        f'<li class="sek-card"><div class="sek-head"><strong>{e(sek["kod"])}</strong>{sedia}</div>'
        f'<p class="sek-name">{e(sek["nama"])}</p>'
        f'<ul class="ua-chips">{"".join(chips)}</ul>'
        f'<p class="sek-zon">Politeknik dan kolej komuniti: zon {e(sek["zon"])}</p></li>')
    tiles.append(
        f'<li><a class="fp-tile" href="#12" data-ke-seksyen="{e(sek["kod"])}" title="Butiran {e(sek["nama"])}">'
        f'<span class="fp-tile-head"><strong>{e(sek["kod"])}</strong>{sedia}</span>'
        f'<span class="ua-chips">{"".join(fchips)}</span></a></li>')

total = sum(kira.values())
assert total == len(rows) == 20, (total, len(rows))
ringkas = "".join(f'<li class="st-sum st-{ST[k]["kelas"]}"><b data-n="{k}">{kira[k]}</b><span>{e(ST[k]["label"])}</span></li>' for k in "SDAB")
bar = "".join(f'<span class="st-{ST[k]["kelas"]}" style="width:{kira[k] * 100 / total:.2f}%"></span>' for k in "SDAB" if kira[k])
fp_nums = "".join(f'<li class="st-{ST[k]["kelas"]}"><b data-n="{k}">{kira[k]}</b><span>{e(ST[k]["label"])}</span></li>' for k in "SDAB")
meta = json.dumps({"api": API, "status": {k: {"label": v["label"], "kelas": v["kelas"]} for k, v in ST.items()}},
                  ensure_ascii=False).replace("</", "<\\/")
depan = f'''<!-- STATUS-RINGKAS:MULA (dijana oleh tools/jana_status.py; jangan sunting secara manual) -->
        <section class="fp-status panel" aria-labelledby="fp-status-title">
          <div class="fp-head">
            <h2 class="fp-title" id="fp-status-title">Status analisis 20 UA</h2>
            <p class="fp-asof"><span class="fp-live" data-sumber hidden>Langsung dari AuditMe</span><span data-asof>Kedudukan pada {e(DATA["kedudukan_pada"])}</span></p>
            <a class="fp-more" href="#12">Butiran penuh</a>
          </div>
          <div class="fp-body">
            <div class="fp-kpi">
              <ul class="fp-nums" aria-label="Ringkasan status 20 UA">{fp_nums}</ul>
              <div class="st-bar" data-bar role="img" aria-label="Taburan status 20 UA">{bar}</div>
            </div>
            <ul class="fp-sek" aria-label="Status mengikut seksyen">{"".join(tiles)}</ul>
          </div>
          <script type="application/json" id="statusUaMeta">{meta}</script>
        </section>
        <!-- STATUS-RINGKAS:TAMAT -->'''
maksud = "".join(f'<li><span class="st st-{ST[k]["kelas"]}">{e(ST[k]["label"])}</span><span>{e(ST[k]["maksud"])}</span></li>' for k in "SDAB")
penapis = '<button class="chip-btn is-on" type="button" data-tapis="semua">Semua</button>' + "".join(
    f'<button class="chip-btn" type="button" data-tapis="{e(s["kod"])}">{e(s["kod"])}</button>' for s in DATA["seksyen"])
folders = [(K1, "1. Rujukan dan Panduan"), (KS, "2. Laporan Audit Dalam UA"), (K2, "3. Analisis AI (Akmal)"),
           (K3, "4. Analisis Pasukan Seksyen"), (K4, "5. Slaid Pembentangan JKA"), (K5, "6. Analisis Perolehan UA"),
           (HZ, "Hasil kerja En. Hazree")]
fl = "".join(f'<a class="btn" href="{e(od(u))}" target="_blank" rel="noopener">{e(t)}</a>' for u, t in folders)
log = "".join(f'<li><b>{e(x["tarikh"])}</b><span>{e(x["perkara"])}</span></li>' for x in DATA["log"])

blok = f'''<!-- STATUS-UA:MULA (dijana oleh tools/jana_status.py daripada data/status-ua.json; jangan sunting secara manual) -->
      <section class="slide" data-slide="12" data-nav="Status analisis UA" data-group="Pemantauan" aria-labelledby="slide-12-title">
        <div class="content-card panel pad status-slide">
          <p class="eyeline">Pemantauan · <span data-asof>Kedudukan pada {e(DATA["kedudukan_pada"])}</span></p>
          <h2 class="slide-title small" id="slide-12-title">Status analisis laporan audit universiti awam</h2>
          <p class="lead">20 UA diagihkan kepada lima seksyen, empat UA bagi setiap seksyen.</p>
          <div class="st-overview">
            <ul class="st-summary" aria-label="Ringkasan status 20 UA">{ringkas}</ul>
            <div class="st-bar" data-bar role="img" aria-label="Taburan status 20 UA">{bar}</div>
          </div>
          <h3 class="block-title">Ringkasan mengikut seksyen</h3>
          <ul class="sek-grid" aria-label="Ringkasan setiap seksyen">{"".join(cards)}</ul>
          <div class="callout">{e(DATA["nota_jka"])}</div>
          <div class="table-head">
            <h3 class="block-title">Butiran setiap UA</h3>
            <div class="chip-row" role="group" aria-label="Tapis mengikut seksyen">{penapis}</div>
          </div>
          <div class="status-wrap" role="region" aria-label="Jadual status setiap UA" tabindex="0">
            <table class="status-table">
              <thead><tr><th scope="col">Seksyen</th><th scope="col">UA</th><th scope="col">Laporan PA 2025</th><th scope="col">Slaid analisis pasukan</th><th scope="col">Analisis AI (Akmal)</th><th scope="col">Analisis perolehan</th><th scope="col">Status</th><th scope="col">Tindakan seterusnya</th></tr></thead>
              <tbody>{"".join(rows)}</tbody>
            </table>
          </div>
          <div class="info-grid">
            <div class="info-box">
              <h3 class="block-title">Maksud status</h3>
              <ul class="status-def">{maksud}</ul>
            </div>
            <div class="info-box">
              <h3 class="block-title">Log kemas kini</h3>
              <ul class="log-list">{log}</ul>
              <p class="small-note">Cara melaporkan kemajuan diterangkan dalam <a href="#13">slaid 13</a>.</p>
            </div>
          </div>
          <h3 class="block-title">Folder rujukan</h3>
          <p class="small-note">Sumber status: {e(DATA["sumber"])}. Semua pautan memerlukan log masuk MyGovUC.</p>
          <div class="actions folder-actions" aria-label="Folder kategori Analisis UA">{fl}</div>
        </div>
      </section>
      <!-- STATUS-UA:TAMAT -->'''

p = ROOT / "index.html"
s = p.read_text(encoding="utf-8")
pola = re.compile(r"<!-- STATUS-UA:MULA.*?<!-- STATUS-UA:TAMAT -->", re.S)
assert len(pola.findall(s)) == 1, "Penanda STATUS-UA tidak ditemui tepat sekali"
s = pola.sub(lambda m: blok, s)
pola2 = re.compile(r"<!-- STATUS-RINGKAS:MULA.*?<!-- STATUS-RINGKAS:TAMAT -->", re.S)
assert len(pola2.findall(s)) == 1, "Penanda STATUS-RINGKAS tidak ditemui tepat sekali"
s = pola2.sub(lambda m: depan, s)
p.write_text(s, encoding="utf-8", newline="\n")
print("OK:", {ST[k]["label"]: v for k, v in kira.items()}, "| kedudukan:", DATA["kedudukan_pada"])
