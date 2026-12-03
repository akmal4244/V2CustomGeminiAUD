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
K1, K2, K3, K4, K5 = (UA + "/1. Rujukan dan Panduan", UA + "/2. Analisis Custom Gemini (Akmal)",
                      UA + "/3. Analisis Pasukan Seksyen", UA + "/4. Slaid Pembentangan JKA",
                      UA + "/5. Analisis Perolehan UA")
LIVE = N + "/14. UNIVERSITI AWAM/LAPORAN UA"
HZ = A + "/5. Akmal Dokumen Kerja/13. Pemantauan Kerja Encik Hazree"
e = html.escape


def od(path):
    """Pautan OneDrive yang memerlukan log masuk (jangan guna pautan kongsi ?e=)."""
    site = "/".join(path.split("/")[:3])
    return SP + site + "/_layouts/15/onedrive.aspx?id=" + quote(path, safe="/")


def a(url, t):
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(t)}</a>'


def nil(t):
    return f'<span class="nil">{e(t)}</span>'


ST = DATA["status"]
kira = {k: 0 for k in ST}
rows, cards = [], []
for sek in DATA["seksyen"]:
    sk = {k: 0 for k in ST}
    chips = []
    for u in sek["ua"]:
        st = u["status"]
        kira[st] += 1
        sk[st] += 1
        pas = u["pasukan"]
        pas_c = (a(od(K3 + "/" + pas[0]), "Salinan") + " · " + a(od(LIVE + "/" + pas[1]), "Fail asal")) if pas else nil("Belum dikemukakan")
        gem_c = a(od(K2 + "/" + u["gem"]), "Folder analisis") if u["gem"] else nil("Tiada")
        per_c = a(od(K5), "Ada") if u["perolehan"] else nil("Tiada")
        lab, cls = ST[st]["label"], ST[st]["kelas"]
        chips.append(f'<li class="ua-chip"><span class="dot st-{cls}" aria-hidden="true"></span>{e(u["ua"])}<span class="sr-only"> – {e(lab)}</span></li>')
        rows.append(
            f'<tr data-seksyen="{e(sek["kod"])}" data-status="{st}">'
            f'<td data-label="Seksyen"><span>{e(sek["kod"])}</span></td>'
            f'<th scope="row" data-label="UA"><span>{e(u["ua"])}</span></th>'
            f'<td data-label="Laporan PA 2025"><span>{e(u["pa"])}</span></td>'
            f'<td data-label="Slaid analisis pasukan"><span>{pas_c}</span></td>'
            f'<td data-label="Analisis AI (Akmal)"><span>{gem_c}</span></td>'
            f'<td data-label="Analisis perolehan"><span>{per_c}</span></td>'
            f'<td data-label="Status"><span><span class="st st-{cls}">{e(lab)}</span></span></td>'
            f'<td data-label="Tindakan seterusnya"><span>{e(u["tindakan"])}</span></td></tr>')
    siap = sk["S"] + sk["D"]
    jumlah = len(sek["ua"])
    cards.append(
        f'<li class="sek-card"><div class="sek-head"><strong>{e(sek["kod"])}</strong>'
        f'<span>{siap}/{jumlah} slaid sedia</span></div>'
        f'<p class="sek-name">{e(sek["nama"])}</p>'
        f'<ul class="ua-chips">{"".join(chips)}</ul>'
        f'<p class="sek-zon">Politeknik dan kolej komuniti: zon {e(sek["zon"])}</p></li>')

total = sum(kira.values())
assert total == len(rows) == 20, (total, len(rows))
ringkas = "".join(f'<li class="st-sum st-{ST[k]["kelas"]}"><b>{kira[k]}</b><span>{e(ST[k]["label"])}</span></li>' for k in "SDAB")
bar = "".join(f'<span class="st-{ST[k]["kelas"]}" style="width:{kira[k] * 100 / total:.2f}%"></span>' for k in "SDAB" if kira[k])
maksud = "".join(f'<li><span class="st st-{ST[k]["kelas"]}">{e(ST[k]["label"])}</span><span>{e(ST[k]["maksud"])}</span></li>' for k in "SDAB")
penapis = '<button class="chip-btn is-on" type="button" data-tapis="semua">Semua</button>' + "".join(
    f'<button class="chip-btn" type="button" data-tapis="{e(s["kod"])}">{e(s["kod"])}</button>' for s in DATA["seksyen"])
folders = [(K1, "1. Rujukan dan Panduan"), (K2, "2. Analisis AI (Akmal)"), (K3, "3. Analisis Pasukan Seksyen"),
           (K4, "4. Slaid Pembentangan JKA"), (K5, "5. Analisis Perolehan UA"), (HZ, "Hasil kerja En. Hazree")]
fl = "".join(f'<a class="btn" href="{e(od(u))}" target="_blank" rel="noopener">{e(t)}</a>' for u, t in folders)
log = "".join(f'<li><b>{e(x["tarikh"])}</b><span>{e(x["perkara"])}</span></li>' for x in DATA["log"])

blok = f'''<!-- STATUS-UA:MULA (dijana oleh tools/jana_status.py daripada data/status-ua.json; jangan sunting secara manual) -->
      <section class="slide" data-slide="12" data-nav="Status analisis UA" data-group="Pemantauan" aria-labelledby="slide-12-title">
        <div class="content-card panel pad status-slide">
          <p class="eyeline">Pemantauan · Kedudukan pada {e(DATA["kedudukan_pada"])}</p>
          <h2 class="slide-title small" id="slide-12-title">Status analisis laporan audit universiti awam</h2>
          <p class="lead">Sebanyak 20 UA diagihkan kepada lima seksyen, iaitu empat UA bagi setiap seksyen. Status disusun daripada {e(DATA["sumber"])}.</p>
          <div class="st-overview">
            <ul class="st-summary" aria-label="Ringkasan status 20 UA">{ringkas}</ul>
            <div class="st-bar" role="img" aria-label="Taburan status 20 UA">{bar}</div>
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
          <p class="small-note">Semua pautan memerlukan log masuk akaun MyGovUC dan kebenaran folder.</p>
          <div class="actions folder-actions" aria-label="Folder kategori Analisis UA">{fl}</div>
        </div>
      </section>
      <!-- STATUS-UA:TAMAT -->'''

p = ROOT / "index.html"
s = p.read_text(encoding="utf-8")
pola = re.compile(r"<!-- STATUS-UA:MULA.*?<!-- STATUS-UA:TAMAT -->", re.S)
assert len(pola.findall(s)) == 1, "Penanda STATUS-UA tidak ditemui tepat sekali"
s = pola.sub(lambda m: blok, s)
p.write_text(s, encoding="utf-8", newline="\n")
print("OK:", {ST[k]["label"]: v for k, v in kira.items()}, "| kedudukan:", DATA["kedudukan_pada"])
