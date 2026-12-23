# Hisobot

Sana: 2026-12-23 09:54

| Ko‘rsatkich | Soni |
|---|---:|
| Topilgan savol | 555 |
| Yechilgan | 555 |
| Tekshirildi | 547 |
| Qayta ko‘rish kerak | 8 |
| Yechimsiz qolgan | 0 |

Qadamlar soni: 1752. Har qadamda alohida “Nega?” izohi bor.

## Bo‘limlar
| Mavzu | Bo‘lim | Jami | Tekshirildi | Qayta ko‘rish |
|---:|---|---:|---:|---:|
| 1 | asosiy | 30 | 30 | 0 |
| 1 | vazifa | 30 | 30 | 0 |
| 2 | asosiy | 30 | 29 | 1 |
| 2 | vazifa | 29 | 28 | 1 |
| 3 | asosiy | 30 | 30 | 0 |
| 3 | vazifa | 30 | 28 | 2 |
| 4 | asosiy | 30 | 28 | 2 |
| 4 | vazifa | 30 | 30 | 0 |
| 5 | asosiy | 30 | 29 | 1 |
| 5 | vazifa | 30 | 30 | 0 |
| 6 | asosiy | 30 | 30 | 0 |
| 6 | vazifa | 30 | 29 | 1 |
| 7 | asosiy | 30 | 30 | 0 |
| 7 | vazifa | 30 | 30 | 0 |
| 8 | asosiy | 31 | 31 | 0 |
| 8 | vazifa | 30 | 30 | 0 |
| 9 | asosiy | 30 | 30 | 0 |
| 9 | vazifa | 30 | 30 | 0 |
| 10 | asosiy | 15 | 15 | 0 |

## Nima qanday tekshirildi
- **Ajratish.** Har sahifaning chap va o‘ng ustunidagi raqamlar nazorat indeksi bilan to‘liq mos keldi. 2-mavzu vazifasida 13-raqam yo‘qligi va 8-mavzuda ikkita 12 borligi tasdiqlandi. 5 ta savol (`8v22`, `8v24`, `8v26`, `8v28`, `9v27`) keyingi ustun yoki betda davom etgan, qismlari birlashtirildi.
- **Shart matni.** Yozilgan shart va variantlardagi barcha raqamlar PDF matn qatlami bilan solishtirildi (`tools/solishtir.py`), formulalar asl rasmga qarab ko‘chirildi.
- **Javob.** Har misol uchun yechimdan alohida hisob kodi bor: natija variantlarga majburan moslanmay topiladi, so‘ng faqat bitta variantga tengligi tekshiriladi (`tools/build.py`).
- **Qadamlar.** 2698 ta sonli tenglik va 3-mavzudagi 138 ta harfiy ayniyat avtomatik tekshirildi. Izoh matnlarini avtomatik tekshirib bo‘lmaydi.
- Yechim ham, tekshiruv kodi ham bitta muallif (Claude) tomonidan yozilgan. Matnli masalalarda shart noto‘g‘ri tushunilgan bo‘lsa, ikkalasi bir xil adashishi mumkin.

## Ustoz ko‘rigi kerak: 8 ta
6 tasida javob harfi tanlanmagan.

- **2-mavzu, asosiy, 5 (14-bet, `2a5`).** Shartda "mumkin" so‘zi bor: bu o‘qilishda I, II, III — uchalasi ham mumkin va bunday variant yo‘q. "Har doim" deb o‘qilsa: qat’iy ma’noda faqat II (B), tub sonlar har xil deb olinsa II va III (D). Harf majburan tanlanmadi, ustoz shartni aniqlashtirishi kerak.
- **2-mavzu, vazifa, 22 (20-bet, `2v22`).** Shartdan doim $a=c$ kelib chiqadi, ya’ni uch son bir-biridan farqli bo‘la olmaydi. "Turli" so‘zini "ixtiyoriy" deb tushunsak, javob 10 (B). Shart matnini ustoz aniqlashtirishi kerak.
- **3-mavzu, vazifa, 19 (31-bet, `3v19`).** Aniq natija $\frac1{x^2y^2}$, bunday variant yo‘q. A variant $\frac1{x^2-y^2}$ da ko‘paytirish belgisi o‘rniga minus bosilgan bo‘lishi mumkin ($x^2\cdot y^2$). Harf majburan tanlanmadi.
- **3-mavzu, vazifa, 21 (31-bet, `3v21`).** Aniq natija $\frac1{y-x}$, u variantlarda yo‘q. Agar oxirgi maxraj $(y+1)$ bo‘lganida javob 1 (B) chiqardi, demak shartda bosma xato bo‘lishi mumkin. Harf majburan tanlanmadi.
- **4-mavzu, asosiy, 14 (35-bet, `4a14`).** Bosma shart bo‘yicha qoldiq $n$ ga bog‘liq (4, 0, 6, 4, 0, 6, ...). Agar ifoda $2^{n+2}+3^{2n+1}+6^{2n+4}$ bo‘lganida $4\cdot2^n+3\cdot2^n+1\equiv1$ — A javob chiqardi, ehtimol shartda bosma xato bor. Harf majburan tanlanmadi.
- **4-mavzu, asosiy, 22 (36-bet, `4a22`).** Bosma shart bo‘yicha qoldiq 1, u variantlarda yo‘q. $3^{79821}$ ning o‘zi 12 qoldiq beradi (B variant), demak "+6" qo‘shiluvchisi yoki variantlar xato bosilgan bo‘lishi mumkin. Harf majburan tanlanmadi.
- **5-mavzu, asosiy, 15 (45-bet, `5a15`).** $P(x)=x^3+x-2$, $Q(x)=-(x+3)$ ham barcha shartlarni qanoatlantiradi, shuning uchun I va II "albatta" to‘g‘ri emas. Muallif, ehtimol, $Q(x)=0$ holini nazarda tutgan (D), lekin shartda buni kafolatlaydigan cheklov (masalan, $P$ ning darajasi 3 dan kichik) yo‘q.
- **6-mavzu, vazifa, 19 (60-bet, `6v19`).** Shartda necha kg yong‘oq olingani yozilmagan. Yechim "280 so‘m — 1 kg yong‘oq narxi" degan tabiiy faraz bilan bajarildi, faqat shunda javob yagona (400).

## Tekshirilgan, lekin shart bo‘yicha izohi bor
- **2-mavzu, asosiy, 14 (15-bet, `2a14`).** Shartda "butun sonlar" deyilgan. Manfiy sonlar olinsa, yig‘indi $-126$ gacha kichrayadi; variantlar natural sonlar nazarda tutilganini ko‘rsatadi.
- **2-mavzu, vazifa, 7 (18-bet, `2v7`).** Shartda "butun sonlar" deyilgan. Manfiy sonlar ham olinsa javob cheksiz ko‘p bo‘lardi; variantlar natural sonlar nazarda tutilganini ko‘rsatadi.
- **4-mavzu, vazifa, 26 (41-bet, `4v26`).** Agar $A$ dan keyingi 1919 ta o‘tish deb tushunilsa, jism $F$ da bo‘ladi. $F$ variantlarda yo‘q, shuning uchun $A$ birinchi bekat sifatida sanalgan.
- **7-mavzu, asosiy, 20 (66-bet, `7a20`).** "20% ga oshirish" bu yerda 70% dan 90% ga (foiz birligi) deb tushunildi: nisbiy 20% olinsa 7 kg chiqadi va variantlarda yo‘q.
- **7-mavzu, asosiy, 30 (67-bet, `7a30`).** Shartda takrorlar soni aniq yozilmagan. Bir marta almashtirilsa $x=3{,}5$ l chiqadi va variantlarda yo‘q; ikki marta bo‘lganda javob 2 l.
- **8-mavzu, vazifa, 8 (81-bet, `8v8`).** "$\frac13$ qismiga qisqartirilsa" iborasi "uchdan bir qismga kamaytirilsa" ma’nosida olindi. "Uchdan bir qismi qoldirilsa" deb o‘qilsa 90 kun chiqadi, u variantlarda yo‘q.
- **8-mavzu, vazifa, 25 (84-bet, `8v25`).** Aniq vaqt 399 soat, ya’ni 16 kun 15 soat. Variantlar butun kunlarda berilgani uchun javob "17-kun" deb olindi.

## Ilova sinovlari: 52 / 52
Tarmoq uzilgan holda, Chromium’da, `file://` orqali (2026-12-23 09:54).

- O‘tdi: 555 noyob ID
- O‘tdi: Har bo‘lim soni
- O‘tdi: Har yozuvda shart, 4 variant, rasm, yechim, ishora, tekshiruv
- O‘tdi: Har qadamda “Nega?” izohi
- O‘tdi: Ko‘chirilgan (takror) yechim yo‘q
- O‘tdi: “19-bet 12” → 2v12
- O‘tdi: “PDF 20 12” → 2v12
- O‘tdi: “2 v 12” → 2v12
- O‘tdi: “19-bet 12-misol” → 2v12
- O‘tdi: “2-mavzu vazifa 12” → 2v12
- O‘tdi: “49-bet 12” → 5v12
- O‘tdi: “PDF 101 15” → 10a15
- O‘tdi: “2 v 13” ogohlantiradi va 12, 14 ni taklif qiladi
- O‘tdi: “75-bet 12” ikki alohida natija
- O‘tdi: “12” guruhlangan, avtomatik ochilmaydi
- O‘tdi: matn: “EKUB k f” → 2v12
- O‘tdi: matn: “Dilshod devor” → 8a12
- O‘tdi: matn: “yong‘oq 280” → 6v19
- O‘tdi: matn: “YONG'OQ 280” → 6v19
- O‘tdi: matn: “x³+2x²−2x+1” → 5v12
- O‘tdi: matn: “x^3+2x^2-2x+1” → 5v12
- O‘tdi: matn: “√(8+√60)” → 1a22
- O‘tdi: matn: “0.00325” → 1a3
- O‘tdi: matn: “0,00325” → 1a3
- O‘tdi: matn: “bodring” → 6a4
- O‘tdi: × · * bir xil
- O‘tdi: Yechim dastlab yashirin
- O‘tdi: Ishora
- O‘tdi: Keyingi qadam
- O‘tdi: Nega? shu qadamda ochiladi
- O‘tdi: Tanlangan qadamdan davom etish
- O‘tdi: Hammasini ko‘rsat
- O‘tdi: Tekshirish
- O‘tdi: Javobni yashir
- O‘tdi: Saqlangan, sahifa yangilangach qoladi
- O‘tdi: Havolani nusxalash
- O‘tdi: Keyingi: 12 dan 14 ga
- O‘tdi: Oldingi
- O‘tdi: Doska: menyu yopiq, javob yashirin
- O‘tdi: Doska: klaviatura
- O‘tdi: Doskadan chiqish
- O‘tdi: Ortga: qidiruv holati saqlanadi
- O‘tdi: Saqlanganlar ro‘yxati
- O‘tdi: Kitobdan tanlash: 76-sahifada 6 savol
- O‘tdi: Bet ustiga bosish
- O‘tdi: Ikkinchi 12 alohida
- O‘tdi: Chop etish: yechimli
- O‘tdi: Chop etish: yechimsiz
- O‘tdi: 555 sahifa: kompyuter 1366px
- O‘tdi: 555 sahifa: telefon 375px
- O‘tdi: Tashqi tarmoq so‘rovi yo‘q
- O‘tdi: JavaScript / yuklash xatosi yo‘q

## Sinab ko‘rilmagan
- `SOZLASH.bat` va `ISHGA_TUSHIRISH.bat` haqiqiy Windows’da ishga tushirilmadi.
- Haqiqiy telefon va printer: telefon kengligi (375 px) va A4 PDF brauzerda taqlid qilindi.
- Firefox va Safari.
