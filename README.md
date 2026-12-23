# Misol yechimi

“Matematika Maxsus dastur 3.0”, 1-qism bo‘yicha 555 ta misolning asl sharti va bosqichma-bosqich yechimi. Internet, ro‘yxatdan o‘tish va kalit kerak emas.

## Ishga tushirish (Windows)
1. ZIP arxivni papkaga to‘liq oching (arxiv ichidan ishlatmang).
2. `SOZLASH.bat` ni bir marta bosing: fayllarni tekshiradi va ish stoliga yorliq qo‘yadi.
3. Keyin yorliqni yoki `ISHGA_TUSHIRISH.bat` ni bosing. Ilova Edge yoki Chrome’da ochiladi.

Boshqa tizimda `app/index.html` faylini brauzerda oching. Papkani ko‘chirsangiz, `SOZLASH.bat` ni qayta bosing.

## Qidiruv
- `19-bet 12` — kitob beti va raqam; `PDF 20 12` — PDF sahifasi; `2 v 12` — 2-mavzu, vazifa, 12 (`a` — asosiy).
- `12` — barcha 12-misollar; `EKUB k f`, `Dilshod devor`, `x^2`, `sqrt` — matn va formula bo‘yicha.
- “Kitobdan tanlash”da betni ochib, savol ustiga bosing.

Doska rejimida: → keyingi qadam, ← orqaga, Esc chiqish. Saqlanganlar shu kompyuterdagi shu brauzerda qoladi.

## GitHub nusxasi
Bu repoda kitob PDF’i (`manba/`), sahifa rasmlari (`app/bet/`) va savol kesmalari (`app/img/`) yo‘q. Shart matni, yechim, qidiruv va doska rejimi ishlaydi. Rasmlarni tiklash uchun to‘liq ZIPdagi shu uch papkani shu joylarga ko‘chiring.

## Papkalar
| Joy | Nima |
|---|---|
| `app/` | ilova: sahifa, baza (`data.js`), savol rasmlari (`img/`), betlar (`bet/`), KaTeX |
| `content/` | yechimlar manbasi (matn) |
| `data/` | `baza.json`, `baza.sqlite`, manba indeksi, import va sinov hisobotlari |
| `tools/` | import, qurish va tekshirish skriptlari |
| `manba/` | siz bergan PDF |
| `HISOBOT.md` | holat, topilgan kitob xatolari, sinovlar |
| `progress.json`, `DAVOM_ETTIRISH.md` | ish holati |

## Yechimni tuzatish
Python 3.10+ kerak: `pip install pymupdf sympy pillow playwright`

- `python tools/import_pdf.py` — PDFdan savollarni qayta ajratish
- `python tools/build.py` — `content/` dan bazani qurish va hamma yozuvni tekshirish
- `python tools/solishtir.py` — ko‘chirilgan shartdagi raqamlarni PDF bilan solishtirish
- `python tools/ayniyat.py` — 3-mavzu qadamlaridagi harfiy tengliklar
- `python tools/sinov.py` — brauzer sinovlari (`playwright install chromium`)

`content/` formati: `@ID` dan keyin har qator bir harf bilan boshlanadi: `S` shart, `O` variantlar (`::` bilan), `T` teglar, `G` berilgan, `H` ishora, `M` usul, `- formula :: tushuntirish :: nega (:: sodda misol)` qadam, `R` harf, `V` tekshiruv, `E` xato, `B` doska, `A` boshqa usul, `N` izoh (`!` — ustoz ko‘rigi kerak), `C` tekshiruv kodi, `W` natija. `S` yoki `O` yozilmasa, PDF matni olinadi. Shart o‘zgarsa, yozuv “Qayta ko‘rish kerak” holatiga o‘tadi; yechimni ko‘rgach `python tools/build.py --tasdiq ID`.
