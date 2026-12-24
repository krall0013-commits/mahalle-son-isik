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

PostgreSQL kalıcı verinin doğruluk kaynağıdır. Redis hızlandırıcı ve geçici veri katmanı olarak kullanılır.

## 3. Mimari

Proje, saf domain mantığını altyapı ve API katmanlarından ayırır.

```text
mahalle-son-isik/
├── app/
│   ├── api/
│   │   ├── routes_runs.py
│   │   ├── routes_recovery.py
│   │   └── routes_map.py
│   │
│   ├── db/
│   │   ├── session.py
│   │   └── models.py
│   │
│   ├── domain/
│   │   ├── clock.py
│   │   ├── rules.py
│   │   └── verifier.py
│   │
│   ├── schemas/
│   │   ├── common.py
│   │   ├── runs.py
│   │   └── recovery_map.py
│   │
│   └── worker/
│       ├── arq_settings.py
│       └── expire_runs.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── acceptance/
│
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 0001_initial_v0_2_3.py
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── pyproject.toml
├── alembic.ini
├── .env.example
└── README.md
```

Bu ağaç hedef mimariyi gösterir. Henüz oluşturulmamış modüller geliştirme dilimleri kapsamında tamamlanacaktır.

## 4. Temel teknik ilkeler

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

## 5. Uygulama durumu

Run start, owner-scoped lookup, opaque checkpoint batch persistence, finish
idempotency, recovery when all LostBag items fit the approved target, and TTL
expiration are implemented. PostgreSQL is authoritative; checkpoint HTTP 200
is returned only after the transaction commits. The ARQ worker expires runs
every 30 seconds and stores its `sys_expire_<run_id>` finish result atomically.

| Dilim | Kapsam | Durum |
| --- | --- | --- |
| Slice 1 | Saf domain modülleri ve unit testleri | Kod mevcut; bu PR başlığı altında bağımsız test sonucu doğrulanmadı |
| Slice 2 | SQLAlchemy modelleri ve Alembic migration | Kod mevcut; gerçek PostgreSQL migration sonucu doğrulanmadı |
| Slice 3 | Run, checkpoint ve finish API'leri | Kod mevcut; uçtan uca çalışma doğrulaması bekliyor |
| Slice 4 | Redis entegrasyonu | Echo cache adapter mevcut; üretim trigger'ı bekliyor |
| Slice 5 | ARQ TTL worker | 30 saniyelik cron ve atomik terminal kayıt kodu mevcut; çalışan job kanıtı yok |
| Slice 6 | PostgreSQL ve Redis entegrasyon testleri | Testler mevcut; bu PR için başarılı çalıştırma kanıtı yok |
| Slice 7 | Kabul ve uçtan uca testler | Testler mevcut; bu PR için başarılı çalıştırma kanıtı yok |

> **Doğrulama durumu:** Kodun depoda bulunması testlerin geçtiğini göstermez. Bu README güncellemesi sırasında PR head SHA `0fb1bec2c6310b289917f700b809875df233cd1a` için GitHub Actions koşusu `action_required` durumundadır; job başlatıldığına veya CI'ın başarılı olduğuna dair kanıt yoktur. Önceden bildirilen yerel test sonuçları bağımsız olarak yeniden çalıştırılmadığından burada başarı olarak sunulmamaktadır.

Finish hash SHA-256 ile canonical UTF-8 JSON üzerinden hesaplanır: object
key'leri sıralı, separator'lar kompakt, Unicode korunur, NaN/Infinity reddedilir.
Hash girdisi `run_id`, `terminal_status` ve opak `payload` içerir;
`finish_request_id` Model A idempotency key'idir ve hash'e dahil değildir.
Event sözleşmesi kesinleşene kadar finish sonucu `UNVERIFIED` kalır.

API, `OWNER_HASH_SALT` ile doğrulanan `player-id.expires_at_utc_ms.hex_hmac_sha256`
bearer token gerektirir. Token'ları güvenilir identity provider üretmelidir;
süresi geçmiş token'lar reddedilir.

Recovery, LostBag item sayısı `ceil(0.40 * base_slots)` hedefini aşmıyorsa
item'ların tamamını alır. Yetersiz kapasitede değişiklik yapmaz; alt küme
seçimi gerektiren durumda `DECISION_REQUIRED` döner.

## 6. Kurulum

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

## 7. Veritabanı migration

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

## 8. Testler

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

## 9. GitHub Actions

`.github/workflows/ci.yml` üzerinden CI süreci yürütülür.

Workflow kontrolleri:

1. Ruff kod kalite kontrolü.
2. Unit testleri.
3. Mypy tip kontrolü.
4. PostgreSQL 16 ve Redis testcontainers entegrasyon testleri, boş DB migration testi.

Workflow push, pull request ve manuel tetikleme ile çalışacak şekilde tasarlanmıştır.

CI'ın başarılı olduğu ancak GitHub Actions üzerinde gerçek bir başarılı koşu görüldüğünde kabul edilir.

## 10. Güvenlik ve yapılandırma

Aşağıdaki değerler ortam değişkenleri üzerinden sağlanır:

- `DATABASE_URL`
- `REDIS_URL`
- `OWNER_HASH_SALT`
- ARQ bağlantı ve worker ayarları

Gerçek gizli anahtarlar, parolalar veya bağlantı bilgileri Git deposuna eklenmemelidir.

`.env` dosyası sürüm kontrolüne alınmamalıdır.

## 11. Kapsam dışı ve bekleyen kararlar

Aşağıdaki konular ayrı karar ve doğrulama gerektirir:

- Echo üretim tetikleyicisinin kesinleştirilmesi.
- `TIMESTAMP_INCONSISTENT` flag'inin TDD'ye eklenmesi veya kaldırılması.
- LostBag hedefini aşan item'lar arasında seçim davranışı.
- Finish event'lerinin doğrulama şemasının kesinleşmesi.
- Rate limit eşiklerinin üretim ölçümleriyle değerlendirilmesi.
- Gerçek zamanlı eşli oyun.

Bu konular sessizce uygulanmış veya onaylanmış kabul edilmemelidir.

## 12. Proje ilkesi

Bu projede tasarım kararı, uygulama izni ve doğrulanmış tamamlanma birbirinden ayrılır.

Bir özelliğin kodda bulunması onun onaylandığı veya doğru çalıştığı anlamına gelmez. Test edilmemiş davranış doğrulanmış olarak raporlanmaz.

**Mahalle: Son Işık — Bir mahalleyi yeniden aydınlatmak, onu yeniden hatırlamakla başlar.**
