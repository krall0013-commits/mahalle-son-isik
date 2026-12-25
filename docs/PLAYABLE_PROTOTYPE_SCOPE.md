# İlk oynanabilir prototip — kapsam ve durum

**Durum:** Kullanıcı tarafından kapsam ONAYLANDI (2026-12-25).  
**Uygulama dalı:** `playable-compose-prototype`  
**Teknoloji:** Kotlin Multiplatform + Compose Multiplatform; ilk deneme Compose Canvas.

## Kabul edilen kapsam

1. Tek ekranlık karanlık sahil sokağı.
2. Dokunma/sürükleme ile hareket eden karakter.
3. Açılıp kapatılabilen Anı Feneri; açık kaldığı sürece tur ışığını tüketir.
4. Fener açıkken görünen eski kablo izi ve sırayla takip edilen rota noktaları.
5. Rota tamamlandıktan sonra jeneratöre gidip etkileşerek tek lambayı yakma.
6. Lambanın tur tamamlandığında kalıcı açık durumda kalması.
7. Beş oyuncuyla gözlem testi:
   - En az üç oyuncu yönlendirme olmadan bir tur daha başlatır.
   - Anı Feneri'nin işlevini yardım almadan keşfeder.
   - Lambanın kalıcı yandığını fark eder ve olumlu tepki verir.

## Açıkça kapsam dışı

- Hesap, sunucu, API ve çevrimiçi eşitleme.
- LostBag ve kurtarma akışı.
- Asenkron oyuncu etkileşimi, eşli oyun ve ödeme.
- Nihai oyun motoru kararı veya üretim mimarisi.

## Prototip davranışları — geçici varsayımlar

- Işık tükenirse tur sıfırlanır; kalıcı mahalle ilerlemesi henüz modellenmez.
- Işık tüketim hızı ve rota mesafeleri oynanış denemesinde ayarlanacak geçici değerlerdir.
- Tek lamba yakıldıktan sonra başarı durumu prototip oturumu içinde korunur; uygulama kapatılıp açıldığında kalıcı kayıt garantisi yoktur.
- Karakter hareketi dokunma hedefi (kademeli yürüyüş) ve sürükleme ile yapılır; ışınlama yoktur.

## Durum / kanıt

Kanıtlar birbirine karıştırılmamalıdır:

- [x] Compose Canvas tabanlı tek sokak sahnesi eklendi.
- [x] Dokunma ve sürükleme ile karakter konumu değiştiriliyor.
- [x] Anı Feneri ve ışık tüketim sayacı eklendi.
- [x] Eski kablo izi ve üç sıralı rota hedefi eklendi.
- [x] Jeneratör etkileşimi ve tek lamba başarı durumu eklendi.
- [x] Android JVM testleri ve debug build: **SUCCESS** — Mobile CI run [`51807676373`](https://github.com/krall0013-commits/mahalle-son-isik/actions/runs/51807676373) (`:composeApp:jvmTest` ve `:androidApp:assembleDebug`).
- [ ] iOS Simulator framework build: **NOT VERIFIED** — aynı Mobile CI çalışmasında iOS işi tamamlanmış başarılı framework derlemesi üretmedi (`cancelled` / runner kuyruğu).
- [ ] Gerçek cihaz testi: **NOT RUN**.
- [ ] Beş oyunculu deneyim testi: **NOT RUN**.
- [ ] Eğlence / oynanabilirlik hipotezi: **NOT VERIFIED**.

**Ayrım:** Kodun depoya eklenmesi tek başına build/test veya eğlence kanıtı değildir. Android JVM testleri ve debug build için yukarıdaki SUCCESS kaydı yalnızca o Mobile CI çalışmasının yürüttüğü kontrolleri kanıtlar; iOS, gerçek cihaz, beş oyunculu gözlem ve eğlence hipotezi ayrı kanıt ister ve henüz doğrulanmamıştır.
