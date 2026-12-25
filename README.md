# Mahalle: Son Işık

**Mahalle: Son Işık**, fırtına sonrası karanlığa gömülen bir sahil mahallesini keşfetme, sakinlerini kurtarma ve mahalleyi birlikte yeniden canlandırma üzerine kurulu mobil oyun projesidir.

Oyuncular kısa keşif turlarında ışık kaynaklarını, kayıp eşyaları ve mahalle sakinlerine ait anıları bulur. Keşfedilen anılar sahiplerine ulaştırıldığında mahallede kalıcı değişimler meydana gelir.

> Her akşam birkaç dakikalığına arkadaşlarınla ışıkları sönen bir mahalleyi keşfet, sakinlerini kurtar ve mahalleyi birlikte yeniden kur.

## 1. Proje hedefleri

- iOS ve Android mobil platformlarını desteklemek.
- Kısa, tekrar oynanabilir keşif turları sunmak.
- Mahalledeki kalıcı ilerlemeyi görünür kılmak.
- Keşif, kaynak toplama ve hikâye anlatımını birleştirmek.
- Asenkron oyuncu etkileşimiyle ortak mahalle gelişimini sağlamak.
- Oyun avantajı sağlayan ödeme mekaniklerinden kaçınan adil bir ekonomi oluşturmak.

Gerçek zamanlı eşli oyun ilk MVP kapsamının dışındadır; sonraki sürümlerde değerlendirilecektir.

## 2. Teknoloji yığını

| Katman | Teknoloji |
| --- | --- |
| Backend dili | Python 3.12 |
| API | FastAPI |
| Veri doğrulama | Pydantic v2 |
| Veritabanı | PostgreSQL |
| ORM | SQLAlchemy 2.0 |
| Migration | Alembic |
| Önbellek ve geçici veri | Redis |
| Arka plan görevleri | ARQ |
| Test | pytest |
| Property-based test | Hypothesis |
| Entegrasyon testleri | testcontainers / PostgreSQL servisi |
| Kod kalitesi | Ruff, mypy |

PostgreSQL kalıcı verinin doğruluk kaynağıdır. Redis hızlandırıcı ve geçici veri katmanı olarak kullanılır.\n\nMobil istemci Kotlin Multiplatform + Compose Multiplatform kullanır; ortak arayüz ve platform bağımlı giriş noktaları ayrıdır.

## 3. Mimari

Proje, saf domain mantığını altyapı ve API katmanlarından ayırır.

```text
mahalle-son-isik/
├── mobile/\n│   ├── composeApp/       # ortak Compose UI + iOS framework\n│   ├── androidApp/       # Android uygulama kabuğu\n│   ├── iosApp/           # SwiftUI host kaynakları\n│   └── gradle/           # mobil build sürümleri\n├── app/
│   ├── api/
│   │   ├── routes_runs.py
│   │   ├── routes_recovery.py
│   │   └── routes_map.py
│   ├── db/
│   │   ├── session.py
│   │   └── models.py
│   ├── domain/
│   │   ├── clock.py
│   │   ├── idempotency.py
│   │   ├── rules.py
│   │   └── verifier.py
│   ├── repositories/
│   │   ├── runs.py
│   │   ├── finish.py
│   │   └── recovery.py
│   ├── schemas/
│   │   ├── common.py
│   │   ├── runs.py
│   │   └── recovery_map.py
│   └── worker/
│       ├── arq_settings.py
│       └── expire_runs.py
├── alembic/
│   ├── env.py
│   └── versions/
│       ├── 0001_initial_v0_2_3.py
│       ├── 0002_recovery_inventory.py
│       └── 0003_recovery_key_and_echoes.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── acceptance/
├── docs/
│   └── IMPLEMENTATION_STATUS.md
├── .github/workflows/ci.yml
├── pyproject.toml
├── alembic.ini
├── .env.example
└── README.md
```

Ağaç, mevcut depo iskeletini gösterir; bazı platform yapılandırmaları (özellikle Xcode proje dosyası) henüz oluşturulmamıştır.

## 4. Mobil istemci\n\nMobil teknoloji kararı: **Kotlin Multiplatform + Compose Multiplatform**. `mobile/composeApp` ortak UI ve Kotlin/Native framework'ünü, `mobile/androidApp` Android launcher uygulamasını, `mobile/iosApp` SwiftUI host kaynaklarını içerir. Bu dilim yalnızca uygulama kabuğudur; oyun mekaniği, yerel simülasyon, offline checkpoint saklama, kimlik doğrulama, API bağlantısı ve Recovery akışı uygulanmış değildir. Xcode proje/signing dosyaları henüz yoktur. Ayrıntı: [mobile/README.md](mobile/README.md).\n\n## 5. Temel teknik ilkeler

### Sunucu otoritesi

- Kalıcı oyuncu ve oyun durumu sunucu tarafından yönetilir.
- İstemci saatine güvenilmez.
- Kritik oyun geçişleri sunucuda doğrulanır.
- Terminal duruma geçmiş bir run üzerinde geç gelen mutasyonlar kabul edilmez.

### Run doğrulaması

Run durumu ile doğrulama durumu birbirinden bağımsız kavramlardır.

**Run durumları:**

- `ACTIVE`
- `EXTRACTED`
- `COLLAPSED`
- `EXPIRED`

**Doğrulama durumları:**

- `VERIFIED`
- `UNVERIFIED`
- `REJECTED`

`ACTIVE` durumunda `verification_status = NULL` olur. Terminal durumlarda doğrulama sonucu dolu olmalıdır. `PENDING` kullanılmaz.

### Idempotency

- Checkpoint tekilliği `(run_id, seq)` üzerinden sağlanır.
- `(run_id, event_id)` benzersizdir.
- Finish istekleri `finish_request_id` ile takip edilir.
- Aynı istek kimliği ve aynı payload tekrarlandığında kayıtlı sonuç döndürülür.
- Aynı kimlikle farklı payload gönderilmesi idempotency çatışmasıdır.

### Zaman standardı

Veritabanında zaman alanları Unix epoch milisaniye olarak saklanır ve `_utc_ms` ekiyle adlandırılır.

Domain katmanında enjekte edilebilir `Clock` kullanılır.

### Echo ve LostBag

- Echo kayıtlarının kalıcı doğruluk kaynağı PostgreSQL'dir.
- Redis Echo verisini hızlandırmak için kullanılır.
- LostBag kurtarma işlemi atomik ve idempotent olmalıdır.
- Başarısız kapasite kontrolü oyuncu veya LostBag durumunu değiştirmemelidir.
- Echo üretim tetikleyicisi ayrı ürün kararıdır; tablo altyapısının bulunması üretim kuralının onaylandığı anlamına gelmez.

## 6. Uygulama durumu

Run start, owner-scoped lookup, opaque checkpoint batch persistence, finish
idempotency, Recovery, persistent Echo records, and TTL expiration code are
present in the repository. Presence of code is not equivalent to full
behavioral or production validation.

| Dilim | Kapsam | Durum |
| --- | --- | --- |
| Slice 1 | Domain modülleri ve unit testleri | Kod mevcut; son CI'da tüm 50 test geçti, ancak bu tek başına kapsamın tamamlandığını kanıtlamaz |
| Slice 2 | SQLAlchemy modelleri ve Alembic migration | Migration upgrade-to-head testi CI'da geçti; downgrade/rollback doğrulaması bekliyor |
| Slice 3 | Run, checkpoint ve finish API'leri | Kod mevcut; CI testleri geçti; kalan şema/kenar durum incelemesi sürüyor |
| Slice 4 | Redis entegrasyonu ve Echo | Redis entegrasyon testleri CI'da geçti; Echo üretim endpoint'i karar beklediği için kapalı |
| Slice 5 | ARQ TTL worker | Kod ve testler mevcut; CI kapsamı dışında çalışan üretim worker kanıtı yok |
| Slice 6 | PostgreSQL ve Redis entegrasyon testleri | CI #43 ve #44 başarılı; #43'te 50 test geçti |
| Slice 7 | Kabul ve uçtan uca testler | Kabul testi dosyası mevcut; tam kabul kapsamı ve ürün akışı kapanmış değil |

> **Doğrulama kaydı:** Snapshot commit `ccdd20a621c9321c41c5439cb1f1449c40126597`
> için GitHub Actions #43 ve #44 başarılıdır. #43 job logunda Ruff, Ruff format,
> Mypy ve pytest tamamlanmıştır; Mypy 27 kaynak dosyasında hata bulmamış, pytest
> 50 test toplamış ve 50 test geçmiştir (4 uyarı). PostgreSQL migration
> upgrade-to-head testi ve üç Recovery testi logda görülür. Bu kanıt migration
> rollback, beş Recovery regresyon testinin tamamı, şema dökümleri veya tam
> constraint incelemesi anlamına gelmez. Ayrıntı:
> [Implementation Status](docs/IMPLEMENTATION_STATUS.md).

Finish hash SHA-256 ile canonical UTF-8 JSON üzerinden hesaplanır: object
key'leri sıralı, separator'lar kompakt, Unicode korunur, NaN/Infinity reddedilir.
Hash girdisi `run_id`, `terminal_status` ve opak `payload` içerir;
`finish_request_id` Model A idempotency key'idir ve hash'e dahil değildir.
Event sözleşmesi kesinleşene kadar finish sonucu `UNVERIFIED` kalır.

API, `OWNER_HASH_SALT` ile doğrulanan
`player-id.expires_at_utc_ms.hex_hmac_sha256` bearer token gerektirir.
Token'ları güvenilir identity provider üretmelidir; süresi geçmiş token'lar
reddedilir.

Recovery, LostBag item sayısı `ceil(0.40 * base_slots)` hedefini aşmıyorsa
item'ların tamamını alır. Yetersiz kapasitede değişiklik yapmaz; alt küme
seçimi gerektiren durumda `DECISION_REQUIRED` döner.

**Açık doğrulamalar:** PostgreSQL downgrade/rollback, beşli Recovery regresyon
setinin tamamı, şema dökümleri ve DB constraint incelemesi henüz tamamlanmış
kanıt olarak kaydedilmemiştir. Echo üretim tetikleyicisi ve bellek dışı LostBag
item seçimi ürün kararı beklemektedir. `IDEMPOTENCY_KEY_CONFLICT` mevcut
davranışı TDD v0.2.4 kararı gelene kadar değiştirilmez.

## 7. Kurulum

Python 3.12 ve PostgreSQL gereklidir.

Sanal ortam oluştur:

```bash
python -m venv .venv
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Bağımlılıkları yükle:

```bash
pip install -e ".[dev]"
```

Ortam dosyasını oluştur:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

`.env` içerisindeki bağlantı ve gizli anahtar değerlerini kendi ortamına göre düzenle.

## 8. Veritabanı migration

Migration'ları uygulamak için:

```bash
alembic upgrade head
```

Mevcut migration sürümünü görmek için:

```bash
alembic current
```

Migration geçmişini görmek için:

```bash
alembic history
```

Migration işlemleri gerçek PostgreSQL üzerinde doğrulanmalıdır.

## 9. Testler

Unit testleri:

```bash
pytest tests/unit/ -v
```

Entegrasyon testleri:

```bash
pytest tests/integration/ -v
```

Tüm testler:

```bash
pytest -v
```

Kod kalitesi:

```bash
ruff check .
```

Tip kontrolü:

```bash
mypy app
```

Test raporlarında `PASSED`, `FAILED`, `SKIPPED` ve `NOT RUN` durumları birbirinden ayrı gösterilmelidir.

SQLite üzerinde yapılan testler PostgreSQL constraint ve transaction davranışının doğrulandığı anlamına gelmez.

## 10. GitHub Actions

`.github/workflows/ci.yml` üzerinden CI süreci yürütülür.

Workflow kontrolleri:

1. Ruff kod kalite kontrolü.
2. Unit testleri.
3. Mypy tip kontrolü.
4. PostgreSQL 16 ve Redis testcontainers entegrasyon testleri, boş DB migration testi.

Workflow push, pull request ve manuel tetikleme ile çalışacak şekilde tasarlanmıştır. Mobil istemci için `.github/workflows/mobile-ci.yml` ayrı Android debug APK ve iOS Simulator framework build işleri tanımlar; gerçek sonuçlar ilgili CI koşusu tamamlandıktan sonra kaydedilir.

CI'ın başarılı olduğu ancak GitHub Actions üzerinde gerçek bir başarılı koşu görüldüğünde kabul edilir.

## 11. Güvenlik ve yapılandırma

Aşağıdaki değerler ortam değişkenleri üzerinden sağlanır:

- `DATABASE_URL`
- `REDIS_URL`
- `OWNER_HASH_SALT`
- ARQ bağlantı ve worker ayarları

Gerçek gizli anahtarlar, parolalar veya bağlantı bilgileri Git deposuna eklenmemelidir.

`.env` dosyası sürüm kontrolüne alınmamalıdır.

## 12. Kapsam dışı ve bekleyen kararlar

Aşağıdaki konular ayrı karar ve doğrulama gerektirir:

- Echo üretim tetikleyicisinin kesinleştirilmesi.
- `TIMESTAMP_INCONSISTENT` flag'inin TDD'ye eklenmesi veya kaldırılması.
- LostBag hedefini aşan item'lar arasında seçim davranışı.
- Finish event'lerinin doğrulama şemasının kesinleşmesi.
- Rate limit eşiklerinin üretim ölçümleriyle değerlendirilmesi.
- Gerçek zamanlı eşli oyun.

Bu konular sessizce uygulanmış veya onaylanmış kabul edilmemelidir.

## 13. Proje ilkesi

Bu projede tasarım kararı, uygulama izni ve doğrulanmış tamamlanma birbirinden ayrılır.

Bir özelliğin kodda bulunması onun onaylandığı veya doğru çalıştığı anlamına gelmez. Test edilmemiş davranış doğrulanmış olarak raporlanmaz.

**Mahalle: Son Işık — Bir mahalleyi yeniden aydınlatmak, onu yeniden hatırlamakla başlar.**
