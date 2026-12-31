# PromoIndo

Kumpulan promo, kode voucher, dan cashback Indonesia. Update otomatis tiap 6 jam dari 64 akun Threads.

**Tech Stack:** HTML · CSS · JavaScript · Python (scraper) · GitHub Actions · Vercel

## Features

- Agregasi promo dari 64 akun Threads
- Update otomatis tiap 6 jam (GitHub Actions)
- Frontend statis (tanpa build step)
- Auto-deploy ke Vercel on push

## Getting Started

```bash
# Jalankan scraper manual
python scripts/scraper.py

# Tes fungsi murni scraper (tanpa dependensi)
python -m unittest discover -s scripts -p 'test_*.py'

# Serve frontend
cd public && python -m http.server 3000
```

## Project Structure

```
scripts/
  scraper.py          → Fetch promo dari 64 akun Threads
public/
  index.html          → Frontend
  data/promos.json    → Data promo (auto-generated)
.github/workflows/    → Daily scraper cron
```

## Deploy

Connected to Vercel. Auto-deploy on push to main.

## License

MIT

## Catatan scraper

Deteksi promo dan kode memakai batas kata ("coffee" bukan "off"). Kode promo harus HURUF BESAR atau angka 4-15 karakter. Tanggal kedaluwarsa yang tidak valid (mis. 31/02/2025) dianggap tidak diketahui dan tidak membuat run gagal. Cicilan 0% bukan diskon.
