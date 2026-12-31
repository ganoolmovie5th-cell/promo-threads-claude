import unittest
from datetime import date

import scraper as s


class IsPromo(unittest.TestCase):
    def test_real_promos(self):
        for t in ["Promo akhir tahun", "Diskon 50% semua menu", "Cashback 20rb", "Dapat voucher gratis", "Flash sale hari ini",
                  "Cicilan 0% 12 bulan", "Beli 1 gratis 1", "diskonnya besar", "Promosi spesial", "Pakai kode HEMAT50", "Off 30% khusus member"]:
            self.assertTrue(s.is_promo_post(t), t)

    def test_substring_false_positives(self):
        for t in ["Coffee shop baru buka di Senayan", "Pengumuman official jadwal", "Profit perusahaan naik", "Freedom of speech",
                  "Wholesale price list", "Offline event hari Sabtu", "Diskusi tentang kodein", "Rating 10% pengguna puas"]:
            self.assertFalse(s.is_promo_post(t), t)


class ExtractCode(unittest.TestCase):
    def test_codes(self):
        self.assertEqual(s.extract_code("Pakai KODE: HEMAT50 sekarang"), "HEMAT50")
        self.assertEqual(s.extract_code("voucher ABCD1234"), "ABCD1234")
        self.assertEqual(s.extract_code("Kode promo: PAYDAY25"), "PAYDAY25")
        self.assertEqual(s.extract_code("Gunakan kode voucher GOFOOD10 ya"), "GOFOOD10")

    def test_plain_words_are_not_codes(self):
        for t in ["Dapatkan voucher belanja di toko kami", "Pakai kode promo ini", "Dapat kupon gratis ongkir", "code review besok"]:
            self.assertIsNone(s.extract_code(t), t)

    def test_length_limits(self):
        self.assertIsNone(s.extract_code("kode ABC"))
        self.assertIsNone(s.extract_code("kode " + "A" * 20))


class ExtractDiscount(unittest.TestCase):
    def test_values(self):
        self.assertEqual(s.extract_discount("Diskon 50% semua"), "50%")
        self.assertEqual(s.extract_discount("hemat 25 %"), "25%")
        self.assertEqual(s.extract_discount("Gratis ongkir seluruh Indonesia"), "Gratis Ongkir")
        self.assertEqual(s.extract_discount("Buy 1 get 1"), "Buy 1 Get 1")
        self.assertIsNone(s.extract_discount("Promo menarik"))

    def test_zero_percent_installment_is_not_a_discount(self):
        self.assertIsNone(s.extract_discount("Cicilan 0% 12 bulan"))
        self.assertEqual(s.extract_discount("Cicilan 0% plus diskon 15%"), "15%")


class ValidUntilAndDates(unittest.TestCase):
    def test_extract_valid_until(self):
        self.assertEqual(s.extract_valid_until("Berlaku s/d 31 Desember 2025"), "31 Desember 2025")
        self.assertEqual(s.extract_valid_until("hingga 15/03/2026"), "15/03/2026")
        self.assertIsNone(s.extract_valid_until("Tanpa batas waktu"))

    def test_parse_date_formats(self):
        self.assertEqual(s.parse_date_id("31 Desember 2025"), date(2025, 12, 31))
        self.assertEqual(s.parse_date_id("31 Des 2025"), date(2025, 12, 31))
        self.assertEqual(s.parse_date_id("5 agu 2026"), date(2026, 8, 5))
        self.assertEqual(s.parse_date_id("31/12/2025"), date(2025, 12, 31))
        self.assertEqual(s.parse_date_id("1-2-26"), date(2026, 2, 1))

    def test_invalid_or_unknown_returns_none_and_never_raises(self):
        for v in ["31/02/2025", "45 Januari 2025", "10/13/2025", "abc", "", None, "31 Foo 2025", "2025-12-31"]:
            self.assertIsNone(s.parse_date_id(v), v)


class Classify(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(s.classify("Diskon KFC dan Starbucks"), "makanan")
        self.assertEqual(s.classify("Nonton bioskop CGV pakai promo"), "hiburan")
        self.assertEqual(s.classify("Hotel Traveloka murah"), "hotel")
        self.assertEqual(s.classify("kalimat tanpa kata kunci"), "lainnya")


class Merge(unittest.TestCase):
    TODAY = date(2026, 1, 15)

    def p(self, text, at, vu=None):
        return {"text": text, "scraped_at": at, **({"valid_until": vu} if vu else {})}

    def test_dedupes_by_first_80_chars_preferring_new(self):
        base = "x" * 80
        new = [self.p(base + "NEW", "2026-01-10")]
        old = [self.p(base + "OLD", "2026-01-01")]
        out = s.merge_promos(new, old, self.TODAY)
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0]["text"].endswith("NEW"))

    def test_newest_first(self):
        out = s.merge_promos([self.p("a", "2026-01-01"), self.p("b", "2026-01-09")], [self.p("c", "2026-01-05")], self.TODAY)
        self.assertEqual([x["text"] for x in out], ["b", "c", "a"])

    def test_drops_expired_keeps_today_and_unparseable(self):
        items = [self.p("old", "1", "31/12/2025"), self.p("today", "2", "15/01/2026"), self.p("future", "3", "1 Februari 2026"),
                 self.p("weird", "4", "segera"), self.p("none", "5")]
        self.assertEqual(sorted(x["text"] for x in s.merge_promos(items, [], self.TODAY)), ["future", "none", "today", "weird"])

    def test_invalid_date_does_not_crash_the_run(self):
        out = s.merge_promos([self.p("bad", "1", "31/02/2025"), self.p("ok", "2")], [], self.TODAY)
        self.assertEqual(len(out), 2)

    def test_limit(self):
        items = [self.p(f"t{i}", f"{i:04d}") for i in range(600)]
        self.assertEqual(len(s.merge_promos(items, [], self.TODAY)), 500)


if __name__ == "__main__":
    unittest.main()
