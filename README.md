# YKSnox - Akıllı Sınav Asistanı 🚀

YKSnox, öğrencilerin sınav sürecini baştan sona yönetebilmesi için tasarlanmış, modern arayüzlü ve tam kapsamlı bir **Kişisel Sınav Asistanı**'dır.

![YKSnox Banner](https://via.placeholder.com/1200x400?text=YKSnox+-+Akıllı+Sınav+Asistanı)

## ✨ Öne Çıkan Özellikler

- **📱 Mobil Uyumlu Dashboard:** Tüm verilerin cebinde! Telefon ve tabletlerden kusursuz erişim.
- **📊 Gelişmiş Analiz:** Ders bazlı net takibi, gelişim grafikleri ve genel ortalama hesaplama.
- **🎯 Odaklanma Sayacı (Pomodoro):** 24, 30 ve 40 dakikalık hazır periyotlar veya kendi belirlediğin süre ile ders çalış.
- **🎵 Sesli Alarm:** Sayaç bittiğinde çalan eğlenceli ve motive edici sesler (Lalala, Trabzon, Zil).
- **📝 Akıllı Not Defteri:** Sınav taktiklerini, formülleri ve hedeflerini kaydet.
- **💡 Günlük Motivasyon:** Her açılışta moral veren rastgele motivasyon sözleri.
- **🔍 SQL Tabanlı Filtreleme:** Veritabanı seviyesinde hızlı ve esnek sorgulama.

## 🛠️ Teknik Altyapı

- **Backend:** FastAPI (Python), SQLAlchemy ORM, SQLite.
- **Frontend:** Vanilla JS, Lucide Icons, Chart.js, CSS3 (Mobile First).
- **DevOps:** Docker, Docker Compose.

## 🚀 Kurulum

### 1. Yerel Çalıştırma (Python)

```bash
# Bağımlılıkları yükle
pip install -r backend/requirements.txt

# Sunucuyu başlat
cd backend
python -m uvicorn main:app --reload
```

### 2. Docker ile Çalıştırma

```bash
docker-compose up --build
```

Uygulama ayağa kalktığında `http://localhost:8000` adresinden erişebilirsiniz.

## 📊 Veritabanı Şeması

Proje **Normalize (3NF)** yapıda bir veritabanı şemasına sahiptir:
- **Users:** Kullanıcı bilgileri.
- **Exams:** Deneme sınavı genel verileri.
- **ExamSubjects:** Ders bazlı detaylı netler.
- **Notes:** Kullanıcı notları.

## 📂 Dosya Yapısı

```text
YKSnox/
├── backend/            # FastAPI API Kodları
├── frontend/           # HTML/JS/CSS Arayüz
├── alarm/              # MP3 Ses Dosyaları
├── docker-compose.yml  # Docker Konfigürasyonu
└── README.md           # Dokümantasyon
```

---
*YKSnox ile başarıya giden yolu planla, odaklan ve kazan!* 🎯
