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
- Karakter hareketi dokunma hedefi ve sürükleme ile yapılır.

## Durum / kanıt

- [x] Compose Canvas tabanlı tek sokak sahnesi eklendi.
- [x] Dokunma ve sürükleme ile karakter konumu değiştiriliyor.
- [x] Anı Feneri ve ışık tüketim sayacı eklendi.
- [x] Eski kablo izi ve üç sıralı rota hedefi eklendi.
- [x] Jeneratör etkileşimi ve tek lamba başarı durumu eklendi.
- [x] Android JVM testleri ve debug build: SUCCESS — Mobile CI run `51807676373` (JVM testleri ve `:androidApp:assembleDebug`).
- [ ] iOS Simulator framework build: NOT VERIFIED — Mobile CI run `51807676373` içinde iOS işi `cancelled`; framework derlemesi tamamlanmadı.
- [ ] Gerçek cihaz testi: NOT RUN.
- [ ] Beş oyunculu deneyim testi: NOT RUN.

Bu prototip kodunun depoya eklenmesi, build/test başarısı veya eğlence hipotezinin doğrulandığı anlamına gelmez.
