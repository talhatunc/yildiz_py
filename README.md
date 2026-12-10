# Yıldız Çizen Kaplumbağa (ROS 2)

Bu paket, ROS 2 `turtlesim` simülasyonundaki kaplumbağayı `(3.0, 3.0)` noktasına götürüp `0°` yönüne hizaladıktan sonra `/clear` servisi ile ekranı temizler ve `kenar` parametresine göre 5 köşeli yıldız çizer.

- **Başlangıç:** `go_to_goal` ile `(3.0, 3.0)` konumuna gider ve yönünü `0°` olarak ayarlar.
- **Bonus (`/clear`):** Çizime başlamadan önce `/clear` servisini çağırarak başlangıç yolunu temizler.
- **Yıldız Çizimi:** 5 kez `kenar` birim ileri gidip `144°` sola döner.
- **Parametre:** `kenar` parametresi varsayılan `4.0` değerindedir ve çalıştırma anında değiştirilebilir.

## Ekran Görüntüsü
![Çalışma Ekran Görüntüsü](Screenshot.png)
