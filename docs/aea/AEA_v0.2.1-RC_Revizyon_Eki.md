# AEA v0.2.1-RC — Onaylı Revizyon Eki

**Belge türü:** Revizyon eki  
**Durum:** Onaylı revizyon metni; bağımsız Fidelity Check tamamlanmış değildir.  
**İlişkili temel metin:** AEA v0.2

## §1.1.1 — Özyineleme ve Öz-Denetim Sınırı
*Hedef: §1.1 sonu | Statü: ONAYLANDI / KABUL*

> AEA'nın güvenilirliği, kendisine bir otorite atfetmesinden değil, kendi koyduğu kuralları kendi önerilerine ve kendi kararlarına karşı da uygulayabilmesinden doğar. AEA'nın kendi üzerinde yaptığı mantıksal denetim, protokolün iç tutarlılığına ilişkin destekleyici bir bulgudur; protokolün gerçek dünyadaki etkinliğinin bağımsız doğrulaması değildir.

## §2.4.1 — L3-A Operasyonel Ayrılık ve Mimari Çeşitlilik
*Hedef: §2.4 sonu | Statü: ONAYLANDI / KOŞULLU KABUL*

> Bu ek, §2.4'te zaten bulunan L3 doğrulama koşullarını (kaynak kimliği ve yetkisi, veri provenansı, sorgu parametreleri, erişim zamanı ve ham yanıt kaydı) ortadan kaldırmaz veya onların yerine geçmez. L3-A (AI Denetçi) rolündeki bir sistem için operasyonel ayrılık zorunludur:
>
> 1. İddia sahibi ve denetçi farklı erişim yetkilerine sahip olmalıdır.
> 2. Denetçinin çalışma ortamı iddia sahibinin ortamından ayrılmalıdır.
> 3. Araç çağrıları ve dış kaynak yanıtları, denetçinin kendi anlatısından bağımsız biçimde kaydedilmeli ve izlenebilir olmalıdır.
> 4. Kayıtların sonradan değiştirilebilirliği ile bu kayıtlar üzerindeki denetçi kontrolü ayrı değerlendirilmelidir.
>
> Farklı AI sağlayıcısı, model veya insan denetçi kullanılması tek başına bağımsızlık kanıtı değildir. Mimari çeşitlilik yalnızca ek güvencedir ve hiçbir şekilde L3 dış kaynak doğrulamasının yerine geçmez. Aynı iddia sahibi AI'ın farklı oturumda çalışması bağımsız denetim oluşturmaz.

## §3.4.1 — Açık Tanık (Public Witness) ve Harici Hash Sabitleme
*Hedef: §3.4 sonu | Statü: ONAYLANDI / DEĞİŞTİRİLMİŞ KABUL*

> Kayıt deposunun eklemeli (append-only) olmaması durumunda, Claim Sheet hash'inin veya zaman damgasının harici ve bağımsız bir platforma sabitlenmesi (Public Witness) kayıt bütünlüğünü ve zaman izini destekler. Ancak bu işlem, kaynağın doğruluğunu, L3'ü, L4*'ı veya mutlak değiştirilemezliği kanıtlamaz.

## §4.6 — Tazelik ve Statü Geçişi
*Hedef: §4.6 sonu | Statü: ONAYLANDI / EKLEME KABUL*

> Tazelik koşulları belirsizse iddia BEKLİYOR statüsüne alınır. Bu durum zorunlu kabul kapılarında ENGELLE sonucunu doğurur. Önceden DOĞRULANDI olan bir iddianın dayandığı kaynak erişilemez hâle gelirse veya tazelik sınırı aşılırsa, yeni kanıt elde edilene kadar ilgili iddia BEKLİYOR statüsüne geçirilir. Azami bekleme süresi ve sonrasındaki işlem proje politikasıyla belirlenir. Belirsizlik, kendiliğinden yanlışlık veya doğruluk anlamına gelmez.

> Önceden DOĞRULANDI olan bir iddianın BEKLİYOR statüsüne geçirilmesi, mevcut Claim Sheet kaydının sessizce değiştirilmesiyle yapılamaz. Statü değişikliği, gerekçesi ve yeni kanıt ihtiyacı belirtilerek ayrı bir karar/revizyon kaydı olarak tutulmalıdır.

## §6.8 — Maskeleme ve Kanıt Saklama
*Hedef: §6 sonu / §7.5 ile ilişkili | Statü: ONAYLANDI / KABUL*

> Kanıtların saklanma süresi (§6.8) ve tazelik süresi (§4.6) birbirinden ayrı tutulur; saklama süresi ve erişim yetkileri proje politikasıyla açıkça tanımlanır. Şifre, token veya kişisel veri (PII) içeren kanıtlar maskelenebilir. Ancak şu altı unsur ayrı ayrı korunmalı ve kaydedilmelidir:
>
> 1. Maskelenen alanların listesi,
> 2. Kullanılan maskeleme yöntemi (mümkünse deterministik),
> 3. Özgün kanıtın bütünlük izi (hash),
> 4. Tam ham kanıtın erişim kontrollü saklama yeri,
> 5. Saklama süresi ve erişim yetkileri,
> 6. Maskelemenin kanıtın anlamını veya yeniden üretilebilirliğini bozup bozmadığı.
>
> Maskelemenin anlamı veya yeniden üretilebilirliği bozması durumunda, bunun yalnızca not edilmesi yeterli değildir: ilgili kanıtın doğrulama için yeterli olup olmadığı ayrıca değerlendirilmelidir.

---

## Hariç Tutulan ve Açık Kayıtlar

- **Ret 01 (4.8.1) ve Ret 02 (5.6):** Öneriler REDDEDİLDİ; ret kayıtlarının düzeltilmiş yazımı KABUL (özgün öneri metinleri eksik; p... sınırı korunur).
- **§3.1 / §5.2 ve §6.2:** Revizyon Eki'ne **eklenmedi** (KARAR BEKLİYOR).
- **JSON revizyonları:** ÖNERİLEN (uygulanmış/onaylanmış değil).

---

## Kayıt ve sınırlılık bildirimi

Bu dosya, konuşmada açıkça kabul edilmiş revizyon metninin GitHub'a aktarılmış nüshasıdır. GitHub'a eklenmesi; bağımsız Fidelity Check, insan hakem incelemesi, Belge B oluşturma izni veya protokolün yürürlüğe girmesi anlamına gelmez.

- FC1: BEKLİYOR
- FC2: BEKLİYOR
- Belge B izni: VERİLMEDİ
- Yürürlük: YOK
