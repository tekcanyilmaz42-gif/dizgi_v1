# dizgi_v1 — 11 Eksenli Masaüstü SMT Dizgi Makinesi & 6 Eksenli Sikloid Robot Kol

> **Dizer, alır, sıradakine geçer.**  
> 5 eksenli masaüstü Pick-and-Place (PnP) mekanizması, entegre 6 eksenli sikloid redüktörlü kart taşıma robot kolu ve 11 adet CAN-bus akıllı step sürücüden oluşan tam açık kaynaklı elektro-mekanik tasarım.

<p align="center">
  <a href="https://tekcanyilmaz42-gif.github.io/?product=dizgi_v1">
    <img src="mekanik/gorunum_genel.png" width="840" alt="dizgi_v1 Genel Görünüm" />
  </a>
</p>

<p align="center">
  <a href="https://tekcanyilmaz42-gif.github.io/?product=dizgi_v1">
    <img src="https://img.shields.io/badge/Kapra%20Robotics-3B%20Etkile%C5%9Fimli%20Vitrin%20%E2%86%92-0071E3?style=for-the-badge" alt="Web Vitrini" />
  </a>
</p>

---

## Sistem Özeti

| Alt Sistem | Temel Özellikler |
|---|---|
| **PnP Gövde (5 Eksen: X, Y, Y2, Z, C)** | `682 × 590 × 359 mm` dış ölçü, `500 × 400 mm` V-slot 2040 şasi, `6 mm` CNC alüminyum plakalar, `320 × 245 mm` kanül alanı, `45 mm` Z kursu (MGN12H + T8×8), `±180°` içi boş 8 mm mil, `0,0125 mm` XY / `0,0025 mm` Z çözünürlük |
| **6 Eksenli Robot Kol (A1–A6)** | Çift fazlı 3B baskı sikloid redüktörler (`A1/A3 1:20`, `A2 GT2 1:4 + sikloid 1:20 = 1:80`, `A4 1:15`, `A5 GT2 1:3`, `A6 doğrudan`), `424 mm` erişim, `4,6 kg` kütle, 4 vantuzlu vakum tutucu |
| **Görüntü & Vakum** | Üst 38×38 M12 USB kamera + alt Pi Kamera (çift LED halka + koruma camı), `XGZP6847A` basınç sensörü, 2× 3 yollu valf, 2× 8×8 mm şerit besleyici |
| **Ana Kontrol Kartı (`ana_taraf`)** | `100 × 80 mm` 4 katman KiCad 10 PCB (**0 DRC hatası**), `ESP32-S3-MINI-1-N8`, `12 V 10 A` giriş + `AOD4185` ters kutup + `NC` Acil Stop, `TPS5450DDA` (5 V Pi 4) + `TPS54202` (6 V pompa/valf), `TJA1050` CAN + `NUP2105L` ESD, 4× `AO3400A` MOSFET çıkışı |
| **Yardımcı Motor Kartı (`can_stepper` ×11)** | `50 × 50 mm` 4 katman KiCad 10 PCB (her NEMA17 motorun arkasında), `ESP32-S3-MINI-1-N8`, `TMC2209-LA-T`, `MT6701CT-STD` 14-bit manyetik açı enkoderi, `TJA1050T` papatya zinciri CAN+12 V, `AUX` limit girişi, `10 kΩ NTC` |

---

## Klasör Yapısı

- [`mekanik/`](mekanik/) — FreeCAD montaj (`dizgi_v1_mekanik.FCStd`), tam `STEP`, 12 sayfa teknik resim (`dizgi_v1_teknik_resim.pdf`), CNC alüminyum `dxf/`, 3B baskı `stl/`, parça listesi (`dizgi_v1_parca_listesi.csv`), 52 hatlı kablo/hortum listesi (`dizgi_v1_kablo_listesi.csv`) ve yüksek çözünürlüklü renderlar
- [`ana_taraf/`](ana_taraf/) — Ana kontrol kartı KiCad 10 şema, 4 katman PCB, Gerber/BOM/CPL, 3B STEP ve 0-hata DRC raporu
- [`can_stepper/`](can_stepper/) — Motor arkası CAN-bus kapalı çevrim step sürücü kartı KiCad 10 şema, 4 katman PCB, Gerber/BOM/CPL ve 3B STEP
- [`video/`](video/) — CAD modelinden üretilmiş 32 s 1080p60 tanıtım filmi (`dizgi_v1_tanitim.mp4`) ve kaynak betikleri (`dizgi_v1_tanitim_kaynak.zip`)

---

## Görseller

| 6 Eksenli Sikloid Kol | Elektronik & CAN Dağıtım | PnP Kafa & Vakum Kanülü |
|---|---|---|
| ![6 Eksenli Kol](mekanik/gorunum_kol.png) | ![Elektronik](mekanik/gorunum_elektronik.png) | ![PnP Kafa](mekanik/gorunum_kafa.png) |
