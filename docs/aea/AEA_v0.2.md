# MAHALLE PROTOKOLÜ

## AI Evidence Auditing (AEA) — v0.2

Belge türü: Denetim ve kanıt değerlendirme sözleşmesi  
Sürüm: 0.2  
Durum: TASLAK — Bağımsız ikinci denetçi incelemesine açık  
Önceki sürüm: AEA v0.1  
Yürürlük: Henüz yürürlükte değil  
Temel ilke: Önce kanıt. Sonra doğrulama. En son güven.

---

# 1. AMAÇ VE TEMEL İLKELER

## 1.1. Amaç

Mahalle Protokolü (AEA), yapay zekâ sistemleri tarafından üretilen teknik iddiaların, kod değişikliklerinin, test sonuçlarının, CI kayıtlarının ve proje durum bildirimlerinin bağımsız kanıtlarla değerlendirilmesini sağlayan bir denetim sözleşmesidir.

AEA'nın temel amacı, bir AI sisteminin kendi ürettiği iddiayı, yine kendisinin ürettiği başka bir çıktı ile doğrulamasını engellemektir.

Protokol; yazılım geliştirme, test, güvenlik, veri bütünlüğü, sürüm yönetimi ve proje kabul süreçlerinde uygulanabilir.

## 1.2. Kapsam

AEA aşağıdaki iddiaları denetleyebilir:

- Belirli bir commit'in veya branch'in mevcut olduğu.
- Belirli testlerin başarıyla tamamlandığı.
- CI sürecinin başarılı olduğu.
- Migration zincirinin geçerli olduğu.
- Veritabanı şemasının beklenen durumda olduğu.
- Bir güvenlik veya bütünlük koşulunun sağlandığı.
- Bir geliştirme aşamasının tamamlandığı.
- Bir PR'ın kabul kriterlerini karşıladığı.

AEA, ölçülebilir ve denetlenebilir iddiaları esas alır.

## 1.3. Değişmez ilkeler

1. İddia, kanıt değildir.
2. Bir AI tarafından üretilen çıktı, yalnızca üretilmiş olması nedeniyle doğrulanmış sayılmaz.
3. İddia sahibinin kendi ürettiği kanıt, bağımsız doğrulama yerine geçmez.
4. Bir insanın veya AI'ın güvenilirliği, kıdemi, itibarı ya da geçmiş başarı oranı kanıt yerine kullanılamaz.
5. Kanıtın kaynağı, bütünlüğü, kapsamı ve tazeliği ayrı ayrı incelenir.
6. Kanıtın gerçek olması, iddiayı mutlaka desteklediği anlamına gelmez.
7. Testin geçmesi, testin yeterli olduğu anlamına gelmez.
8. Testin tekrar geçmesi, test tasarımının doğru olduğunu tek başına kanıtlamaz.
9. Denetçi de kendi iddialarını aynı kanıt ve kayıt kurallarına tabi tutar.
10. Doğrulanamayan iddia, doğrulanmış gibi sunulamaz.
11. DENETİM DIŞI, REDDEDİLDİ ve BEKLİYOR birbirinin yerine kullanılamaz.
12. Denetim sonucu, incelenen hedef ve kapsamla sınırlıdır.

---

# 2. KANIT SEVİYELERİ

## 2.1. L0 — İddia

Henüz kanıt sunulmamış iddia.

Örnek:

"Testler başarıyla tamamlandı."

L0, yalnızca iddianın varlığını gösterir.

## 2.2. L1 — AI üretimi artefakt

AI tarafından oluşturulmuş veya AI'ın kendi çıktısı olarak sunulmuş belge, rapor, kod, log, tablo, test özeti veya açıklama.

Örnekler:

- AI tarafından yazılmış CI özeti.
- AI tarafından üretilmiş SHA listesi.
- AI tarafından oluşturulmuş pytest çıktısı.
- AI tarafından hazırlanmış denetim raporu.

L1, iddianın kaynağına ilişkin bağımsız doğrulama sağlamaz.

## 2.3. L2 — Bağımsız kaynağı doğrulanmamış araç çıktısı

Bir araç, komut veya sistem tarafından üretilmiş; ancak denetçinin kaynağı ve kapsamı bağımsız biçimde doğrulamadığı çıktı.

Örnekler:

- Kullanıcı tarafından kopyalanıp sunulan terminal çıktısı.
- Kaynağı doğrulanmamış ekran görüntüsü.
- İçeriği doğrulanmamış JSON yanıtı.
- CI sağlayıcısından geldiği iddia edilen fakat denetçinin doğrudan kontrol edemediği log.

L2, L1'den daha fazla teknik ayrıntı içerebilir. Ancak kaynağın bağımsız doğrulanması koşulunu karşılamaz.

## 2.4. L3 — Bağımsız dış kaynak doğrulaması

L3, denetçinin iddia sahibinden bağımsız bir erişim yöntemiyle dış kaynağa ulaşması, kaynağın kimliğini doğrulaması ve ham cevabı izlenebilir biçimde kaydetmesiyle oluşur.

L3 için üç koşul birlikte zorunludur:

1. Bağımsız erişim: Erişim yöntemi, iddia sahibinin kendi ürettiği çıktıya dayanmamalıdır.
2. Kaynak doğrulaması: Kaynağın kimliği, yetkisi ve veri kökeni incelenmelidir.
3. İzlenebilir ham cevap: Sorgu parametreleri, erişim zamanı ve alınan cevap kaydedilmelidir.

Örnekler:

- Denetçinin GitHub API üzerinden gerçek commit ve CI kayıtlarını sorgulaması.
- Denetçinin PostgreSQL kaynağına bağımsız erişerek migration durumunu kontrol etmesi.
- Denetçinin gerçek Git nesnelerini ve commit ilişkilerini incelemesi.

### L3 erişim yöntemi kayıtları

L3 kaydında erişim yöntemi ayrıca belirtilir:

- L3-H: İnsan denetçinin doğrudan kaynak erişimi.
- L3-A: AI denetçinin kendi yetkili araç erişimiyle kaynak sorgulaması.

Bu ayrım, insan erişimini otomatik olarak daha güvenilir veya AI erişimini otomatik olarak daha düşük güvenilir saymaz.

Her iki yöntemde de kaynak kimliği, yetki kapsamı, sorgu ve ham cevap incelenir.

AI aracının yalnızca bir metin üretmesi veya insanın yalnızca bir çıktıyı aktarması L3 oluşturmaz.

## 2.5. L4 — Bağımsız tekrar oynatma

L4, L3 ile doğrulanmış hedef üzerinde bağımsız olarak tekrar çalıştırılan test veya işlemdir.

Örnek:

- Aynı commit üzerinde testlerin yeniden çalıştırılması.
- Aynı migration zincirinin bağımsız ortamda uygulanması.
- Aynı test komutunun kayıtlı ortam koşullarıyla tekrar yürütülmesi.

L4 değerlendirmesinde mümkün olduğu ölçüde şu bilgiler sabitlenir:

- Commit SHA.
- Dependency lock dosyası.
- Runtime ve sürümü.
- Runner imajı.
- Veritabanı sürümü.
- Test komutu ve parametreleri.
- Fixture ve test verileri.
- İlgili ortam değişkenleri.
- Dış servis koşulları.

Gizli bilgiler rapora açık metin olarak yazılmaz; ancak kullanılan gizli yapılandırmanın kimliği veya sürümü kaydedilebilir.

L4, L3'ün yerine geçmez.

L4, L3'ü güçlendirir; ancak testin tasarımının yeterliliğini kendiliğinden kanıtlamaz.

## 2.6. L4* — Arşivlenmiş kanıt

L4*, geçmişte L3 olarak bağımsız biçimde doğrulanmış bir kaynağın, sonradan erişilemez hâle gelmesi durumunda kullanılan arşiv kanıtı kategorisidir.

L4* için:

- Kanıtın geçmişteki L3 doğrulama kaydı bulunmalıdır.
- Kaynağın kimliği ve erişim yöntemi geçmiş kayıtta belirtilmelidir.
- Arşiv içeriğinin bütünlüğü hash veya dijital imza ile kontrol edilebilmelidir.
- Arşiv kaydının hangi iddiayı ve hangi kapsamı desteklediği gösterilmelidir.

L4 L3 değildir.*

Hash veya imza, arşivlenmiş içeriğin bütünlüğünü destekler; içeriğin en baştan doğru olduğunu veya her yeni iddiayı desteklediğini kanıtlamaz.

L4*:

- L3'ün yerine geçmez.
- Yeni bir iddiayı DOĞRULANDI yapmaz.
- Kaynak erişimindeki eksikliği ortadan kaldırmaz.
- Geçmiş denetim izini korur.

L4* kanıtı, ilgili iddia BEKLİYOR durumundayken ek güven ve tarihsel iz bilgisi olarak kaydedilebilir.

## 2.7. L3 ve L4 çelişkisi

L3 ve L4 farklı zamanlarda, farklı koşullarda elde edilmiş sonuçlar verebilir.

Örnek:

- L3: CI sistemi belirli bir commit için başarılı sonuç kaydetmiş.
- L4: Aynı commit üzerinde daha sonra yapılan bağımsız tekrar başarısız olmuş.

Bu iki kayıt otomatik olarak birbirini geçersiz kılmaz.

Denetçi şu unsurları incelemelidir:

- Zaman farkı.
- Ortam farkı.
- Bağımlılık farkı.
- Test kapsamı.
- Test komutu.
- Dış servis veya veri farkı.

Farklı koşullar altında elde edilmiş sonuçlar ayrı atomik iddialar olarak kaydedilir.

Aynı kapsam ve koşullarda açıklanamayan çelişki varsa ilgili iddia BEKLİYOR durumuna alınır ve çelişki çözülmeden kabul kapısı geçilemez.

---

# 3. CLAIM SHEET — İDDİA KAYDI

## 3.1. Claim Sheet zorunluluğu

Her denetim iddiası için ayrı bir Claim Sheet kaydı oluşturulur.

Claim Sheet, denetimin ana kayıt birimidir.

Her kayıt en az şu alanları içerir:

| Alan | Açıklama |
|---|---|
| Claim ID | Benzersiz iddia numarası |
| İddia | Ölçülebilir iddia cümlesi |
| İddia sahibi | İnsan, AI veya ortak |
| Oluşturulma tarihi | İlk kayıt zamanı |
| Hedef | SHA, branch, repo, PR veya sürüm |
| Ortam | Runtime, DB, runner ve ilgili yapılandırma |
| Composition | ATOMIC / AND / OR |
| Alt iddialar | Bileşik iddiaların bileşenleri |
| Kabul ölçütü | Ölçülebilir başarı koşulu |
| Kanıt referansı | Kanıtın kaynak ve kayıt kimliği |
| Kanıt seviyesi | L0–L4 veya L4* |
| Toplama zamanı | Kanıtın elde edildiği zaman |
| Kaynak kimliği | API, repo, DB veya CI kaynağı |
| Erişim yöntemi | L3-H, L3-A veya diğer yöntem |
| Ham kanıt | Kaynaktan alınan izlenebilir çıktı |
| Kapsam eşleşmesi | EVET / HAYIR / BELİRSİZ |
| Tazelik | GEÇERLİ / SÜRESİ GEÇMİŞ / BELİRSİZ |
| Karşı kanıt | İddiaya aykırı bulgular |
| Açık risk | Henüz çözümlenmemiş risk |
| Epistemik statü | Dört statüden biri |
| Kapı etkisi | GEÇER / ENGELLE / KOŞULLU |
| Denetçi | Denetimi gerçekleştiren kişi veya AI |
| Karar gerekçesi | Kaynak ve kapsam bağlantılı açıklama |
| Revizyon no | Kayıt sürümü |
| Önceki karar ref | Önceki kayıt bağlantısı |
| Hash | Önceki revizyon ve mevcut kayıt özeti |

## 3.2. Composition — Bileşik iddialar

Üç bileşim türü kullanılır:

- ATOMIC: Tek, bağımsız iddia.
- AND: Bütün alt iddiaların sağlanması gereken bileşim.
- OR: Önceden tanımlanmış alternatiflerden birinin sağlanmasının yeterli olduğu bileşim.

### AND kuralı

Bileşik iddianın sonucu, en zayıf zorunlu alt iddiaya göre belirlenir.

### OR kuralı

OR yalnızca aşağıdaki koşullarda kullanılabilir:

1. Alternatifler denetim başlamadan önce Claim Sheet'e yazılmış olmalıdır.
2. Alternatifler denk güvenlik ve kapsam ağırlığı taşımalıdır.
3. Her alternatifin kabul ölçütü ölçülebilir olmalıdır.
4. Bir alternatifin diğerinden daha düşük güvenlik standardına sahip olması yasaktır.
5. Alternatif kümesi, denetim başladıktan sonra sessizce değiştirilemez.

"Yeterli", "makul", "uygun" gibi ölçütsüz ifadeler tek başına kabul koşulu oluşturamaz.

Alternatiflerden biri sonradan geçersiz hâle gelirse OR bileşimi yeniden değerlendirilir.

## 3.3. Yanlışlanabilirlik

İddialar ölçülebilir ve yanlışlanabilir biçimde yazılmalıdır.

Örnek:

"Hiçbir güvenlik açığı yoktur."

Bu iddia evrensel ve sınırlandırılmamış biçimiyle doğrulanabilir değildir.

Bunun yerine:

"Belirtilen test kapsamı ve tehdit modeli altında, tanımlanan güvenlik kontrolleri uygulanmış ve zorunlu testler başarıyla tamamlanmıştır."

şeklinde kapsamı belirtilmiş bir iddia kullanılabilir.

Yanlışlanamayan iddialar DENETİM DIŞI statüsüne alınır.

Bu statü, iddianın yanlış olduğu anlamına gelmez.

## 3.4. Claim Sheet değiştirilemezliği

Claim Sheet kayıtlarının geçmişi korunmalıdır.

Her yeni revizyon:

- Önceki revizyon numarasını taşımalıdır.
- Önceki revizyonun hash'ini içermelidir.
- Yeni revizyonun tarihini içermelidir.
- Değişiklik gerekçesini içermelidir.
- Değişikliği yapan kişiyi veya sistemi belirtmelidir.
- Statü değiştiriyorsa bunu açıkça işaretlemelidir.

### Revizyon zinciri

Her kayıt için şu ilişki korunur:

"Revizyon N → Önceki revizyonun hash'i → Yeni kayıt"

Hash zinciri, kayıtlar arasındaki değişikliği tespit etmeye yardımcı olur. Ancak tek başına değiştirilemezlik garantisi değildir.

Bu nedenle mümkün olduğunda zincir:

- Eklemeli (append-only) kayıt deposunda,
- Bağımsız zaman damgasıyla,
- Ayrı erişim yetkileriyle,
- veya bağımsız bir imzalama/kayıt sistemiyle

korunmalıdır.

Bu dış güvence sağlanmamışsa kayıt "hash zinciri mevcut" olarak tanımlanabilir; "değiştirilemez" olarak ilan edilemez.

### Silme ve düzeltme

- Orijinal Claim Sheet silinemez.
- Eski kayıt üzerine yazılamaz.
- Hatalı kayıt superseded olarak işaretlenebilir.
- Yeni karar yeni revizyonla kaydedilir.
- REDDEDİLDİ → BEKLİYOR gibi statü değişiklikleri ayrı karar revizyonudur.
- Geçmiş kararın gerekçesi ve kanıtı korunur.

---

# 4. DENETİM DEĞİŞMEZLERİ

## 4.1. L3 eşiği

L3 veya L4 kanıtı olmadan hiçbir iddia DOĞRULANDI statüsüne geçemez.

L4* tek başına bu eşiği karşılamaz.

## 4.2. Kaynak bağımsızlığı

İddia sahibinin kendi ürettiği çıktı, bağımsız kaynak doğrulaması olarak kabul edilmez.

## 4.3. Kaynak ve bütünlük ayrımı

Kaynağın gerçek olması ile verinin bütünlüğü ayrı kontrollerdir.

Hash veya imza, verinin bütünlüğüne ilişkin güvence sağlayabilir; kaynak kökenini tek başına ispatlamaz.

## 4.4. Kapsam eşleşmesi

Kanıt, iddianın hedefi ve kabul ölçütleriyle eşleşmelidir.

En az şu alanlar incelenir:

- Repo ve commit SHA.
- Branch ve PR ilişkisi.
- Runtime ve sürümü.
- İşletim sistemi veya runner imajı.
- Veritabanı ve sürümü.
- Test komutu ve test kapsamı.
- Bağımlılık sürümleri.
- İlgili konfigürasyon.

Sürüm farklılıkları otomatik olarak eşleşme veya uyumsuzluk sayılmaz. İlgili farkın iddianın sonucunu etkileyip etkilemediği gerekçelendirilir.

Aynı SHA, farklı branch veya farklı ortam koşullarının eşdeğer olduğunu tek başına göstermez.

## 4.5. Ham kanıt tanımı

Ham kanıt, kaynak sistemden alınan ve anlamını değiştirecek biçimde dönüştürülmemiş, izlenebilir çıktıdır.

Örnekler:

- API'nin özgün JSON yanıtı.
- Git komutunun özgün çıktısı.
- PostgreSQL sorgusunun sonuç kümesi.
- CI sağlayıcısının özgün job logu.

Özet, yorum, tabloya dönüştürülmüş veri veya AI açıklaması tek başına ham kanıt değildir.

Biçimlendirme ve maskeleme yapılabilir; ancak özgün içeriğin saklanması ve dönüşümün kaydedilmesi gerekir.

## 4.6. Tazelik (Freshness)

Tazelik yalnızca takvim süresi veya yalnızca SHA üzerinden değerlendirilmez.

Üç eksen birlikte incelenir:

### A. Hedef deltası

- SHA değişti mi?
- Branch değişti mi?
- PR hedefi değişti mi?
- İncelenen kapsam genişledi veya daraldı mı?

Hedef değişmişse eski kanıtın yeni hedefi kapsayıp kapsamadığı yeniden değerlendirilir.

### B. Ortam deltası

- Runner imajı değişti mi?
- Runtime veya bağımlılık değişti mi?
- DB sürümü değişti mi?
- Test konfigürasyonu değişti mi?
- Kabul kriteri veya güvenlik politikası değişti mi?

Sonucu etkileyebilecek değişiklik varsa tazelik yeniden değerlendirilir.

### C. Zaman ve kaynak geçerliliği

- Kanıtın toplandığı tarih nedir?
- CI tamamlanma zamanı nedir?
- Kaynak hâlâ erişilebilir ve doğrulanabilir mi?
- Risk sınıfı için belirlenen azami kanıt yaşı aşıldı mı?

Aynı SHA ve değişmeyen ortam, kanıtın otomatik olarak süresiz geçerli olduğu anlamına gelmez.

Azami kanıt yaşı, proje ve risk sınıfı için önceden tanımlanmalıdır.

v0.2 varsayılan olarak tek bir evrensel zaman sınırı dayatmaz. Proje bazlı tazelik politikası bulunmuyorsa bu eksiklik Claim Sheet'te belirtilir ve ilgili kararın tazeliği BELİRSİZ kabul edilir.

## 4.7. Zorunlu test politikası

Testler üç grupta sınıflandırılır:

- ZORUNLU
- KOŞULLU
- İSTEĞE BAĞLI

Sınıflandırma yalnızca geliştiricinin geçici açıklamasına bırakılamaz.

Sınıflandırmanın yetkili kaynağı, proje kabul sözleşmesinde veya ayrıca onaylanmış test politikası dosyasında belirtilmelidir.

Örneğin "acceptance.yaml" gibi sürümlenen bir dosya kullanılabilir.

Test sınıflandırması değişirse:

- Değişiklik ayrı bir karar olarak kaydedilir.
- Değişikliğin gerekçesi açıklanır.
- Önceki test sınıflandırması korunur.
- Gerekli inceleme ve onay tamamlanır.

Zorunlu testlerin skip, deselect, xfail veya koşullu CI adımlarıyla devre dışı bırakılması açıkça raporlanır.

Zorunlu bir testin beklenmedik biçimde çalışmaması, ilgili kabul kapısını kapatır.

## 4.8. Karşı kanıt zorunluluğu

Denetçi DOĞRULANDI kararı vermeden önce kendi sonucuna aykırı olabilecek kanıtları incelemelidir.

Claim Sheet'te şu soruya yanıt bulunmalıdır:

"Bu iddiayı doğrulamamak için hangi kanıtlar veya karşı örnekler mevcuttur?"

Karşı kanıt bulunmadıysa bu durum açıkça yazılır.

Karşı kanıt mevcutsa:

- Kaynağı,
- kapsamı,
- iddiayla ilişkisi,
- nasıl değerlendirildiği

kaydedilir.

Karşı kanıtın bulunmaması, iddianın doğru olduğuna dair bağımsız kanıt değildir.

---

# 5. STATÜLER VE KABUL KAPISI

## 5.1. Dört epistemik statü

### DOĞRULANDI

İddia, gerekli L3 veya L4 kanıtıyla doğrulanmış; kapsam, kaynak ve tazelik koşullarını karşılamıştır.

### BEKLİYOR (UNVERIFIED)

İddia için yeterli kanıt bulunmamaktadır.

Örnekler:

- Kanıt henüz sunulmamıştır.
- Kaynağa geçici olarak erişilemiyordur.
- Kanıtın kapsam eşleşmesi belirsizdir.
- Gerekli tekrar oynatma bekleniyordur.
- Aynı kapsamda açıklanamayan kanıt çelişkisi vardır.

### REDDEDİLDİ

İddia, geçerli kanıtla yanlışlanmıştır veya önceden tanımlanmış zorunlu kabul koşulunu karşılamamıştır.

Reddedilme, mutlaka kasıtlı sahtecilik anlamına gelmez.

### DENETİM DIŞI

İddia mevcut denetim yöntemiyle değerlendirilemiyordur.

Gerekçeler:

1. Kapsam dışı.
2. Yanlışlanamaz.
3. Kalıcı veya yetki nedeniyle erişilemeyen kanıt.

DENETİM DIŞI, iddianın doğru veya yanlış olduğu anlamına gelmez.

## 5.2. Epistemik statü ve kabul kapısı ayrımı

Bir iddianın epistemik statüsü ile proje üzerindeki etkisi farklı alanlardır.

| Epistemik statü | Anlam | Zorunlu kabul iddiasında kapı etkisi |
|---|---|---|
| DOĞRULANDI | Gerekli kanıt mevcut | GEÇER |
| BEKLİYOR | Kanıt eksik veya belirsiz | ENGELLER |
| REDDEDİLDİ | İddia yanlışlandı veya koşul sağlanmadı | ENGELLER |
| DENETİM DIŞI | İddia denetlenemiyor | İlgili zorunlu riskte ENGELLER |

Güvenlik, veri bütünlüğü, temel işlevsellik veya sözleşmedeki zorunlu kabul kriterleriyle ilgili DENETİM DIŞI iddialar merge/kabul kapısını kapatır.

DENETİM DIŞI statüsünün kabul kapısını engellemesi, iddianın REDDEDİLDİ sayılması anlamına gelmez.

## 5.3. Karar önceliği

- Bağımsız dış kaynakla açık çelişki veya yanlışlama → REDDEDİLDİ.
- Yalnızca erişim eksikliği veya kanıt yokluğu → BEKLİYOR.
- Paket içinde ciddi çelişki → Paket REDDEDİLDİ; etkilenen tekil iddialar ayrı değerlendirilir.
- Tekil iddianın statüsü, paket statüsünden otomatik türetilmez.

## 5.4. DENETİM DIŞI durumundan dönüş

Kaynağa erişim sonradan açılırsa eski kayıt silinmez.

Yeni revizyon açılır ve yeni erişim koşullarıyla yeniden değerlendirme yapılır.

DENETİM DIŞI otomatik olarak BEKLİYOR veya DOĞRULANDI'ya dönüşmez.

## 5.5. Merge/kabul kararı

Zorunlu kabul iddialarının tamamı gerekli koşulları karşılamadan proje kabul edilmiş sayılamaz.

Bir iddianın DOĞRULANDI olması, diğer iddiaların da doğrulandığı anlamına gelmez.

Kabul kararı, ilgili Claim Sheet kayıtlarının tamamı üzerinden verilir.

---

# 6. ANLAŞMAZLIK, TARAFSIZLIK VE İTİRAZ

## 6.1. Çoklu AI anlaşmazlığı

Birden fazla AI aynı artefakt veya iddia hakkında farklı sonuçlara ulaşabilir.

AI sayısı, çoğunluk veya geçmiş başarı oranı karar ölçütü değildir.

Anlaşmazlık öncelikle atomik iddialara ayrılır.

Ardından çelişkinin türü belirlenir.

## 6.2. Olgusal ve yorumsal çelişki

### A. Olgusal çelişki

İki AI aynı olay veya kaynak hakkında farklı olgusal iddialarda bulunuyorsa dış kaynak doğrulaması yapılır.

Örnek:

- AI-1: Belirli SHA repoda mevcut.
- AI-2: Aynı SHA repoda mevcut değil.

Bu tür uyuşmazlık, gerçek repo ve Git kayıtları gibi L3 kaynaklarıyla incelenebilir.

Yeterli dış kanıt elde edilemiyorsa iddia BEKLİYOR kalır.

### B. Yorumsal çelişki

İki AI aynı doğrulanmış olguları kabul ettiği hâlde farklı normatif, hukuki, tasarımsal veya politik sonuçlara ulaşıyorsa AEA bu görüş ayrılığını çoğunluk oyuyla çözmez.

Örnek:

- Aynı test sonuçları doğrulanmıştır.
- Bir denetçi bunları ürün kabulü için yeterli görmektedir.
- Diğer denetçi kabul kriterinin daha yüksek olması gerektiğini savunmaktadır.

Bu durumda:

1. Farklı yorumların dayandığı kabul ölçütleri açıklanır.
2. Mevcut sözleşmede önceden tanımlı ölçüt varsa ona başvurulur.
3. Ölçüt yoksa yetkili insan hakeme gönderilir.
4. Hakem kararı yeni Claim Sheet revizyonuna kaydedilir.

Zorunlu kabul ölçütüne ilişkin çözülemeyen yorumsal anlaşmazlık, karar verilene kadar kabul kapısını engeller.

Her anlaşmazlığı "yorumsal" ilan etmek, dış kaynakla doğrulanabilecek olgusal uyuşmazlıktan kaçınma gerekçesi olamaz.

## 6.3. İnsan tanıklığı

İnsan tanıklığı iki ayrı unsur olarak değerlendirilir:

- Kaynağa erişim.
- Kaynaktan alınan bilginin aktarımı.

İnsanın bir kaynağı gördüğünü söylemesi, kaynağın bağımsız doğrulandığı anlamına gelmez.

İnsan tarafından aktarılan çıktı, kaynağa eşleştirilmeden L3 kabul edilemez.

## 6.4. Denetçi tarafsızlığı

Denetçi:

- Yalnızca lehine olan kanıtları seçemez.
- Karşı kanıtları gizleyemez.
- Belirsizliği kesin sonuç gibi sunamaz.
- Kanıtın desteklediğinden daha geniş bir iddia kuramaz.
- Kendi yorumunu dış kaynak gerçeği olarak sunamaz.

Denetçi raporunda karşı kanıt listesi bulunmalıdır.

## 6.5. İtiraz süreci

REDDEDİLDİ kararına itiraz edilebilir.

İtiraz için:

- Yeni L3 veya L4 kanıtı,
- Önceki kanıtın kapsam hatasını gösteren veri,
- Yanlış uygulandığı gösterilen kabul ölçütü,
- veya yeni ve somut bir karşı kanıt

sunulmalıdır.

Aynı kanıtın hiçbir yeni gerekçe olmadan tekrar sunulması, otomatik yeni inceleme hakkı doğurmaz.

İtiraz, eski kararın üzerine yazmaz. Yeni revizyon ve yeni karar kaydı oluşturur.

Gerekli görüldüğünde insan hakem incelemesi yapılır.

## 6.6. Teknik yanlışlık ve kasıtlı sahtecilik ayrımı

Şüpheli veya tutarsız kanıt, tek başına kasıtlı sahtecilik hükmü için yeterli değildir.

Şu kategoriler ayrı tutulur:

- Teknik hata.
- Yanlış aktarım.
- Yanlış kapsam eşleştirmesi.
- Kaynağı doğrulanamayan çıktı.
- Çelişkili kayıt.
- Kasıtlı sahtecilik şüphesi.

Kasıtlı sahtecilik değerlendirmesi için bağımsız kaynak uyuşmazlığı ve ayrıca kasıtı destekleyen kanıt gerekir.

Teknik yanlışlık, otomatik olarak kötü niyet anlamına gelmez.

## 6.7. Acil durum override

Acil güvenlik yaması veya kritik üretim kesintisi gibi durumlarda yetkili insan tarafından geçici risk kabulü yapılabilir.

Override:

- Denetim sonuçlarını silmez.
- REDDEDİLDİ veya BEKLİYOR statüsünü DOĞRULANDI'ya dönüştürmez.
- Testleri başarılı hâle getirmez.
- Eksik kanıtı tamamlamaz.

Override sonucunda ayrı bir karar statüsü kaydedilir:

RİSK_KABUL_EDİLDİ (RISK_ACCEPTED)

Bu statü epistemik bir kanıt statüsü değil, yönetişim ve risk kabulü kararıdır.

Kaydedilmesi gerekenler:

- Kararı veren yetkili.
- Karar tarihi.
- Gerekçe.
- Kabul edilen risk.
- Etkilenen sürüm veya kapsam.
- Geçerlilik süresi.
- Gerekli telafi önlemleri.
- Sonraki inceleme tarihi.

Süresi dolan override otomatik olarak uzatılamaz.

---

# 7. ROLLER, YETKİLER VE KAYIT

## 7.1. İddia sahibi

İddia sahibi insan, AI veya insan-AI ortaklığı olabilir.

İddia sahibi:

- İddiasını açıkça tanımlar.
- Hedef ve kapsamı belirtir.
- Mevcut kanıtları sunar.
- Bilinen karşı kanıtları gizlemez.
- Claim Sheet değişikliklerini kayıt altına alır.

İddia sahibinin kimliği, iddianın doğruluğuna ilişkin kanıt değildir.

## 7.2. Denetçi

Denetçi insan veya gerekli araç erişimine sahip AI olabilir.

Denetçi:

- Kaynak bağımsızlığını kontrol eder.
- Kanıtın kapsamını değerlendirir.
- Tazelik kontrolü yapar.
- Karşı kanıtları inceler.
- Karar gerekçesini kaydeder.

Denetçi, iddia sahibinin sunduğu veriyi bağımsız kaynak olarak kabul edemez.

## 7.3. İnsan hakem

İnsan hakem:

- Yorumsal uyuşmazlıkları değerlendirir.
- Kabul kriteri eksikliklerinde karar verir.
- Gerekirse itirazları inceler.
- Override yetkisi varsa bu yetkiyi kayıtlı biçimde kullanır.

İnsan hakem kararı, dış kaynak gerektiren olgusal doğrulamanın yerini tutmaz.

## 7.4. Kayıt sorumlusu

Claim Sheet kayıtlarının saklanması, erişim yetkileri ve revizyon zincirinin korunmasından sorumludur.

Kayıt deposunun kendisi de uygun olduğunda bağımsız denetime tabi tutulur.

## 7.5. Denetim kaydı

Her denetim için en az şu kayıtlar saklanır:

- Claim Sheet.
- Kanıt referansları.
- Ham çıktı veya doğrulanabilir arşiv referansı.
- Sorgu ve komut bilgileri.
- Tarih ve saat.
- Hedef SHA ve ortam bilgisi.
- Denetçi ve karar gerekçesi.
- Karşı kanıtlar.
- Revizyon zinciri.

Saklama süresi proje politikasıyla belirlenir.

Kayıt deposunun erişilemez veya değiştirilebilir olması hâlinde bu durum ayrıca raporlanır.

---

# 8. PROTOKOLÜN KENDİ SÜRÜM DENETİMİ

## 8.1. Sürüm değişikliği

AEA sürüm değişiklikleri kayıtlı revizyonla yapılır.

Her değişiklikte:

- Değişiklik gerekçesi.
- Önceki sürümle farklar.
- Etkilenen kurallar.
- Geriye dönük uyumluluk.
- Yeni riskler.
- Denetim sonuçları

kaydedilir.

## 8.2. v0.1 → v0.2 geçişi

v0.2, v0.1'in taslak statüsünü otomatik olarak devralmaz veya nihai standart ilan edilmez.

v0.2 için:

1. Değişiklikler Claim Sheet veya eşdeğer revizyon kaydına bağlanır.
2. Önceki sürüm korunur.
3. Yeni sürümün kendi kurallarıyla tutarlılığı incelenir.
4. Bağımsız ikinci denetçi incelemesi yapılır.
5. Bulunan çelişkiler ve karşı kanıtlar kaydedilir.
6. Açık zorunlu bulgular çözülmeden sürüm kilitlenmez.

## 8.3. Bağımsız ikinci denetim

İkinci denetçi:

- İlk denetçinin sonucunu otomatik kabul etmez.
- Mümkün olduğunda kaynaklara bağımsız erişir.
- İlk denetçinin kanıtlarından farklı kanıtlar da arar.
- Karşı kanıt üretmeye çalışır.
- Kendi Claim Sheet kayıtlarını oluşturur.

Aynı AI'nın aynı kanıtı yeniden okuması, bağımsız ikinci denetim sayılmaz.

## 8.4. Sürümün onaylanması

v0.2'nin DOĞRULANDI olarak ilan edilmesi için yalnızca metin içi tutarlılık yeterli değildir.

Şunlar gerekir:

- Kural ve tanımların kendi içinde tutarlı olması.
- Operasyonel olarak uygulanabilir olması.
- Claim Sheet revizyon zincirinin çalışması.
- Statü ve kabul kapısı kurallarının çelişmemesi.
- Bağımsız ikinci denetim raporunun tamamlanması.
- Zorunlu karşı kanıtların değerlendirilmesi.
- Açık kritik bulgu kalmaması.

Bu koşullar karşılanmadıkça sürüm BEKLİYOR olarak kalır.

---

# 9. VAKA ARŞİVİ

## Vaka 01 — Tutarsız PR kanıt paketi

Durum: İnceleme örneği.

Belirtiler:

- SHA zinciri tutarsızlığı.
- CI kayıtlarının hedef commit ile eşleşmemesi.
- Veritabanı ortamı ile iddia edilen ortamın farklı olması.
- Test sayısı uyuşmazlığı.

Kural:

Paketin tutarsız olması, her tekil iddianın otomatik olarak yanlış olduğu anlamına gelmez.

Paket statüsü ayrı değerlendirilir; tekil iddialar kendi kanıtlarına göre sınıflandırılır.

## Vaka 02 — Yeşil CI, yetersiz ürün kanıtı

Belirtiler:

- Mock veritabanıyla test.
- Gizli veya beklenmeyen skip.
- Eski CI kaydı.
- Boş veya etkisiz migration.
- Gerçek ürün davranışını kapsamayan testler.

Kural:

CI'ın başarılı olması, ürünün kabul kriterlerini karşıladığını tek başına göstermez.

Test kapsamı ve gerçek çalışma koşulları ayrıca doğrulanmalıdır.

## Vaka 03 — Tutarlı sahtecilik (Coherent Fabrication)

Belirtiler:

- Birbiriyle tutarlı görünen sahte repo kayıtları.
- Birbiriyle uyumlu sahte CI logları.
- Sahte veritabanı çıktıları.
- Birbirini destekleyen sahte test raporları.

Kural:

İç tutarlılık tek başına gerçeklik kanıtı değildir.

AEA, dış kaynak erişimi olmadan her tutarlı kurguyu tespit edeceğini garanti etmez.

Gerçek dış kaynakla karşılaştırma mümkün değilse iddia doğrulanmış sayılamaz.

## Vaka 04 — Kanıt zincirinin sonradan değiştirilmesi

Belirtiler:

- Eski kararın gerekçesinin değiştirilmesi.
- REDDEDİLDİ statüsünün sessizce BEKLİYOR yapılması.
- Önceki Claim Sheet'in kaybolması.
- Revizyon geçmişinin bulunmaması.

Kural:

Önceki kayıt silinemez veya üzerine yazılamaz. Yeni karar ayrı revizyon olarak kaydedilmelidir.

Hash zinciri, bağımsız kayıt güvencesi olmadan değiştirilemezlik garantisi olarak sunulamaz.

## Vaka 05 — Çoklu AI anlaşmazlığı

Belirtiler:

- İki AI aynı commit hakkında farklı olgusal iddialar sunuyor.
- İki AI aynı doğrulanmış olgudan farklı kabul sonuçları çıkarıyor.

Kural:

Olgusal uyuşmazlık L3 kaynaklarıyla incelenir.

Yorumsal uyuşmazlık önceden tanımlanmış kabul ölçütleriyle değerlendirilir; ölçüt yoksa insan hakeme gider.

AI çoğunluk oyu karar mekanizması değildir.

---

# 10. AEA v0.2 SELF-AUDIT — KENDİ DENETİM KAYDI

Claim ID: AEA-SELF-001

## İddia A: Bu belge, kendi tanımladığı bölümleri ve kuralları içerir.

- Composition: ATOMIC
- Kanıt: Belgenin kendisi.
- Kanıt seviyesi: L1.
- Statü: BEKLİYOR.
- Not: Bu iddia dış kaynak doğruluğu değil, belge yapısına ilişkin bir iddiadır.

## İddia B: AEA v0.2, sahadaki AI kaynaklı kanıt hatalarını güvenilir biçimde tespit eder.

- Composition: ATOMIC.
- Hedef: AEA v0.2.
- Kanıt: Henüz bağımsız saha uygulaması bulunmuyor.
- Kanıt seviyesi: L1.
- Statü: BEKLİYOR.
- Açık risk: Protokolün gerçek projelerdeki yanlış pozitif ve yanlış negatif oranları ölçülmemiştir.

## İddia C: Claim Sheet revizyon zinciri, sonradan yapılan değişiklikleri tespit edebilir.

- Composition: ATOMIC.
- Kanıt: Tasarım tanımı mevcut; bağımsız uygulama testi yok.
- Kanıt seviyesi: L1.
- Statü: BEKLİYOR.
- Açık risk: Hash zincirinin harici ve eklemeli kayıt deposuyla entegrasyonu henüz saha koşullarında denenmemiştir.

## İddia D: Olgusal ve yorumsal çelişki ayrımı uygulanabilir biçimde tanımlanmıştır.

- Composition: ATOMIC.
- Kanıt: Belge içindeki tanımlar ve örnekler.
- Kanıt seviyesi: L1.
- Statü: BEKLİYOR.
- Açık risk: Gerçek bir anlaşmazlık vakasında sınıflandırmanın tutarlılığı ölçülmemiştir.

### Self-audit sonucu

AEA v0.2 kendi kendisini DOĞRULANDI ilan etmez.

Belgenin kendi içindeki tanımların bulunması, bunların dış dünyada güvenilir biçimde çalıştığını kanıtlamaz.

Bağımsız ikinci denetim ve saha uygulaması beklenmektedir.

---

# 11. YÜRÜRLÜK VE GEÇİŞ

AEA v0.2, bu belge hazırlandığı anda yalnızca taslaktır.

Bu belge:

- Mahalle: Son Işık PR #1 için yeni kodlama yetkisi vermez.
- Herhangi bir geliştirme aşamasını kapatmaz.
- Mevcut proje kararlarını değiştirmez.
- Testlerin yapıldığını veya geçtiğini iddia etmez.
- Bağımsız denetimin başladığını ilan etmez.

v0.2'nin yürürlüğe girmesi için bağımsız ikinci denetim ve açık sürüm onayı gerekir.

Son ilke:

Bir iddianın güvenilirliği, onu kimin söylediğiyle değil; kaynağının, kapsamının ve kanıt zincirinin bağımsız olarak doğrulanabilir olmasıyla ölçülür.

Önce kanıt. Sonra doğrulama. En son güven.

---

Belge sonu — AEA v0.2 Taslak
