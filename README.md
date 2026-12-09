# V2CustomGeminiAUD — Latihan Custom Gemini V8

Laman latihan Custom Gemini untuk Analisis Laporan Audit Universiti, kini **V8**: satu Gemini Skill berpandu 5 langkah untuk pegawai bukan teknikal. Tiada prompt panjang; pengguna hanya muat naik laporan, taip `MULA`, kemudian `TERUSKAN`. HTML/CSS/JavaScript statik, 13 slaid.

**Laman:** https://akmal4244.github.io/V2CustomGeminiAUD/#1

## Mulakan analisis (V8)

1. Buka [Skill V8 `analisis-universiti-v8`](https://gemini.google.com/customize/skills/d/1trtwrsFdttS8hysOqr8NTfcGOal5ypMb?usp=sharing) dengan akaun @mohe.gov.my dan klik Add (sekali sahaja).
2. Muat naik semua laporan audit bagi satu universiti, taip `MULA`.
3. Ikut 5 langkah dalam sembang; taip `TERUSKAN` setiap kali diminta:
   1. Semak dokumen dan tajuk pengauditan (Kod Tajuk).
   2. Senarai isu audit: ID `PU[n]-[KOD]-[NN]`, kategori K1–K7, Kemungkinan x Impak, tahap risiko, **rujukan m/s**.
   3. Isu berulang (dengan matriks ✔️ untuk slaid), ringkasan kategori dan tahap risiko keseluruhan.
   4. Fokus pengurusan, semakan konsistensi penarafan, rumusan 3 ayat.
   5. JSON imej rumusan (sudah diisi) dan jadual Semakan Automatik.
4. Semak: semua ✅, dan sahkan 3 rujukan m/s secara rawak dengan laporan asal.
5. Salin JSON ke sembang Gemini baharu → Buat imej (16:9). Taip `SLAID` untuk susunan templat slaid.

Skill V8 dimiliki akaun nurakmal@mohe.gov.my dan dikongsi kepada organisasi MyGovUC (Viewer). Laman tidak memuat naik laporan pengguna. Contoh latihan ialah sintetik.

## Logik V8 (ringkas)

- Kategori: K1 Tadbir Urus, K2 Tiada Mandat, K3 Kesilapan / Isu Teknikal, K4 Kecuaian, K5 Pembaziran, K6 Pemborosan, K7 Penyelewengan / Ketirisan. Sifat isu dahulu (K7 → K2 → K5 → K6), kemudian punca (K4 / K3 / K1). Tiada K8; "Belum dikelaskan" jika bukti tidak cukup.
- Skor = Kemungkinan (1–4) x Impak (1–4). Rendah 1–4, Sederhana 5–8, Tinggi 9–12, Kritikal 13–16.
- Keseluruhan: SEPARA jika ada isu belum lengkap → KRITIKAL jika ada Kritikal → TINGGI jika Tinggi ≥ 33.3% → SEDERHANA jika 10%–33.3% atau isu berulang merentas tahun → RENDAH.
- Fokus pengurusan disusun: skor tertinggi → K7/K2 → isu berulang → nilai RM terbesar.

## Muat turun

- [Arahan Skill V8 (.txt)](downloads/Arahan_Skill_V8.txt)
- [Panduan K1–K7, rubrik risiko dan templat JSON imej V8 (.md)](downloads/Panduan_Analisis_UA_V8.md)
- [Contoh laporan sintetik untuk latihan (.txt)](downloads/Contoh_Laporan_Sintetik_V8.txt)
- [Matriks risiko 4×4 (.pdf)](downloads/Markah_Risiko_4x4.pdf)

Bahan V6/V7 kekal dalam folder `downloads/` dan sejarah Git sebagai arkib, tetapi tidak diterbitkan ke Pages.

## Semakan dan penerbitan

```sh
python tests/check_site.py
python -m http.server 8765 --bind 127.0.0.1 --directory .
```

Workflow `.github/workflows/pages.yml` menjalankan semakan kemudian menerbitkan hanya HTML, aset dan fail muat turun V8. Push ke main mencetuskan GitHub Pages.

Jangan terbitkan laporan audit sebenar, maklumat akses, token atau kata laluan. Hasil skill ialah draf bantuan AI untuk semakan juruaudit.

## Kemas kini status analisis UA (slaid 12)

Data status disimpan dalam `data/status-ua.json` (kedudukan, status setiap UA dan log). Slaid 12 dijana semula daripada data ini:

```sh
python tools/jana_status.py
python tests/check_site.py
```

Jangan sunting kandungan antara penanda `STATUS-UA:MULA` dan `STATUS-UA:TAMAT` dalam `index.html` secara manual. Mekanisme pelaporan oleh pasukan seksyen diterangkan dalam slaid 13; Penyelaras menjalankan `/kemas-kini-status-ua` dalam Claude Code. Fail `data/` dan `tools/` tidak diterbitkan ke GitHub Pages.

### Status langsung daripada AuditMe

Halaman depan (slaid 1) memaparkan jalur ringkas status 20 UA; jubin seksyen membuka slaid 12 dengan tapisan seksyen tersebut. Apabila laman dibuka, skrip memanggil API awam AuditMe `api/status-ua-awam.php` (status sahaja: kod UA, status, tindakan; tiada penemuan, risiko atau pautan dokumen) mengikut turutan dalam `API` di `tools/jana_status.py`:

1. `https://auditme.akmalmarvis.com/api/status-ua-awam.php` (production, selepas modul Analisis UA dideploy);
2. `https://uad.tail2fdc6c.ts.net/auditme/api/status-ua-awam.php` (AuditMe lokal melalui Tailscale Funnel, hanya apabila PC hidup).

Jika kedua-duanya gagal, data statik daripada `data/status-ua.json` kekal dipaparkan. Data langsung ditanda "Langsung dari AuditMe". Pegawai menghantar output Gem V7 melalui AuditMe (menu Analisis Risiko > Analisis UA); sistem menyemak secara automatik dan menaikkan status apabila lulus.

## Kredit

Sistem Dibangunkan Sepenuhnya Oleh Akmal Marvis ©2026. Reka bentuk dan aset dikekalkan daripada laman asal CustomGeminiAUD.
