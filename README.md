# Telegram Remote PC Controller

Telegram üzerinden **kendi bilgisayarınızı telefonunuzdan** güvenli şekilde uzaktan kontrol etmenizi sağlayan açık kaynaklı bir Windows agent uygulaması.

> Bu proje yalnızca **kişisel kullanım** amacıyla geliştirilmiştir: evde veya ofiste kendi PC'nize telefondan erişmek, dosya almak, ekran görüntüsü almak ve temel sistem işlemlerini yapmak için tasarlanmıştır.

![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

---

## Ekran Görüntüleri

### Ana Menü
Telegram'dan `/start` komutu ile açılan inline keyboard menüsü:

![Ana Menü](docs/screenshots/screenshot-1.png)

### Komut Listesi
`/help` komutu ile tüm komutların listelenmesi:

![Komut Listesi](docs/screenshots/screenshot-2.png)

### Sistem & Uygulama Kontrolü
Ping, uygulama açma/kapama ve sistem yanıtları:

![Sistem Kontrolü](docs/screenshots/screenshot-3.png)

### Uzaktan Ekran Görüntüsü
Telefondan `/screenshot` komutu ile anlık masaüstü görüntüsü:

![Ekran Görüntüsü](docs/screenshots/screenshot-4.png)

### Webcam Desteği
Telefondan `/webcam` komutu ile kamera görüntüsü alma:

![Webcam](docs/screenshots/screenshot-5.png)

---

## Özellikler

| Kategori | Özellikler |
|----------|-----------|
| **Ekran** | Screenshot, canlı ekran takibi, webcam, çoklu monitör |
| **Sistem** | CPU/RAM/Disk durumu, uptime, ping, işlem listesi |
| **Güç** | Shutdown, restart, sleep, lock (onay sistemi ile) |
| **Fare** | Hareket, tıklama, kaydırma, konum sorgulama |
| **Klavye** | Metin yazma, hotkey kombinasyonları |
| **Dosyalar** | Klasör listeleme, dosya gönderme/alma |
| **Uygulamalar** | Chrome, Discord, Spotify, Steam, VS Code vb. |
| **Güvenlik** | OWNER_ID kontrolü, rate limiting, detaylı loglama |

---

## Yasal Uyarı ve Sorumluluk Reddi

**Bu yazılım yalnızca kendi bilgisayarınızı kendi Telegram hesabınız üzerinden kontrol etmek için geliştirilmiştir.**

### İzin Verilen Kullanım

- Kendi PC'nize telefondan erişmek
- Kendi dosyalarınızı uzaktan yönetmek
- Kendi bilgisayarınızın sistem durumunu izlemek
- Kişisel verimlilik ve uzaktan erişim ihtiyaçları

### Yasaklanan Kullanım

Aşağıdaki kullanımlar **kesinlikle yasaktır**:

- Başkalarının bilgisayarlarına **izinsiz** erişmek
- Üçüncü şahısların cihazlarına agent kurmak (rızaları olmadan)
- Casus yazılım, stalkerware veya gizli izleme amacıyla kullanmak
- Kurumsal veya kamu sistemlerine yetkisiz müdahale
- Veri hırsızlığı, şantaj veya dolandırıcılık
- Herhangi bir yasadışı faaliyette kullanmak

### Sorumluluk Reddi

Bu proje **"OLDUĞU GİBİ" (AS IS)** sunulmaktadır. Geliştiriciler ve katkıda bulunanlar:

- Yazılımın kullanımından doğabilecek **doğrudan veya dolaylı zararlardan sorumlu değildir**
- **Yasadışı kullanımdan** kaynaklanan hiçbir sorumluluk kabul etmez
- Kullanıcının yazılımı nasıl kullandığına dair **tüm sorumluluğu kullanıcıya bırakır**
- Yazılımın belirli bir amaca uygunluğu konusunda **garanti vermez**

Yazılımı indirerek, kurarak veya kullanarak bu koşulları kabul etmiş sayılırsınız. Yerel yasalarınıza uygun kullanım **tamamen sizin sorumluluğunuzdadır**.

> ⚠️ Yetkisiz bilgisayar erişimi birçok ülkede **suçtur** ve ciddi yasal yaptırımlara tabidir.

---

## Mimari

```
Telegram (Telefon)
       ↓
Telegram Bot API
       ↓
Python Agent (main.py)
       ↓
Modüler Handler'lar
       ↓
Windows API / Sistem İşlemleri
```

---

## Kurulum

### Gereksinimler

- Windows 10/11
- Python 3.12+
- Telegram hesabı
- BotFather'dan alınmış bot token

### Adım 1: Projeyi İndirin

```bash
git clone https://github.com/KULLANICI_ADIN/remotepc.git
cd remotepc
```

### Adım 2: Sanal Ortam Oluşturun

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Adım 3: Telegram Bot Oluşturun

1. Telegram'da [@BotFather](https://t.me/BotFather) ile konuşun
2. `/newbot` komutunu gönderin
3. Bot adı ve kullanıcı adı belirleyin
4. Size verilen **Bot Token**'ı kaydedin

### Adım 4: Telegram User ID'nizi Öğrenin

1. [@userinfobot](https://t.me/userinfobot) veya [@getmyid_bot](https://t.me/getmyid_bot) ile konuşun
2. Size verilen **User ID**'yi kaydedin

### Adım 5: Yapılandırma

```bash
copy .env.example .env
```

`.env` dosyasını düzenleyin:

```env
BOT_TOKEN=your_bot_token_here
OWNER_ID=your_telegram_user_id
```

> **Önemli:** `.env` dosyasını asla GitHub'a yüklemeyin. Token ve ID'nizi kimseyle paylaşmayın.

### Adım 6: Çalıştırın

```bash
python main.py
```

veya `start.bat` dosyasına çift tıklayın.

---

## Telegram Komutları

### Temel

| Komut | Açıklama |
|-------|----------|
| `/start` | Ana menü (inline keyboard) |
| `/help` | Tüm komutları listele |
| `/ping` | Bağlantı testi |
| `/status` | Sistem durumu |

### Ekran

| Komut | Açıklama |
|-------|----------|
| `/screenshot` | Ekran görüntüsü (PNG) |
| `/live` | Canlı ekran (2 sn aralık) |
| `/stoplive` | Canlı ekranı durdur |
| `/webcam` | Webcam fotoğrafı |
| `/webcam_live` | Canlı webcam |
| `/stopwebcam` | Webcam canlıyı durdur |

### Güç Yönetimi (Onay Gerekir)

| Komut | Açıklama |
|-------|----------|
| `/shutdown` | Bilgisayarı kapat |
| `/restart` | Yeniden başlat |
| `/sleep` | Uyku modu |
| `/lock` | Ekranı kilitle |

### Fare & Klavye

```
/mouse move 500 300
/mouse click
/mouse doubleclick
/mouse rightclick
/mouse scroll up
/mouse scroll down

/type Merhaba Dünya
/hotkey ctrl c
/hotkey alt tab
/hotkey win r
```

### Dosyalar

```
/list desktop
/list downloads
/send dosya.txt
/send_latest
/openfolder desktop
```

### Diğer

```
/open chrome
/close discord
/openurl https://google.com
/clipboard
/setclipboard metin
/processes
/kill chrome.exe
/explorer
```

---

## Güvenlik

Bu proje güvenlik odaklı tasarlanmıştır:

- **OWNER_ID**: Sadece tanımlı Telegram kullanıcısı erişebilir
- **Rate Limiting**: Dakikada maksimum 10 komut (yapılandırılabilir)
- **Onay Sistemi**: Shutdown/restart gibi kritik işlemler onay gerektirir
- **Loglama**: Tüm işlemler ve yetkisiz erişimler loglanır
- **Exception Handling**: Hatalar uygulamayı çökertmez

### Güvenlik Önerileri

1. `.env` dosyasını **asla** paylaşmayın veya Git'e eklemeyin
2. Bot token'ınızı kimseyle paylaşmayın
3. `OWNER_ID` olarak **sadece kendi** Telegram ID'nizi kullanın
4. Agent'ı yalnızca **kendi bilgisayarınızda** çalıştırın
5. Kullanmadığınızda agent'ı durdurun
6. Bot token'ınız sızdıysa [@BotFather](https://t.me/BotFather) üzerinden **hemen yenileyin**

---

## Proje Yapısı

```
remotepc/
├── main.py                 # Ana giriş noktası
├── start.bat               # Windows başlatıcı
├── build.spec              # PyInstaller yapılandırması
├── LICENSE                 # MIT License
├── requirements.txt
├── .env.example
├── docs/
│   └── screenshots/        # README ekran görüntüleri
├── config/
│   └── apps.json           # Uygulama yolları
├── src/
│   ├── config.py
│   ├── core/               # Güvenlik, logging, rate limiting
│   ├── handlers/           # Bot komutları & menüler
│   ├── modules/            # Özellik modülleri
│   └── utils/
└── tests/
```

---

## PyInstaller ile .exe Oluşturma

```bash
pip install pyinstaller
pyinstaller build.spec
```

Oluşan exe: `dist/RemotePCAgent.exe`

> `.env` dosyasını exe ile aynı klasöre koyun.

---

## Testler

```bash
pytest tests/ -v
```

---

## Hata Ayıklama

| Sorun | Çözüm |
|-------|--------|
| Bot başlamıyor | `.env` dosyasında `BOT_TOKEN` ve `OWNER_ID` doğru mu kontrol edin |
| "Erişim yetkiniz yok" | `OWNER_ID` değerinin kendi Telegram ID'niz olduğundan emin olun |
| Screenshot çalışmıyor | Agent'ı yönetici olarak çalıştırmayı deneyin |
| Webcam açılamıyor | Windows gizlilik ayarlarından kamera iznini kontrol edin |
| Fare/Klavye çalışmıyor | Agent'ın aktif masaüstünde çalıştığından emin olun |

Log dosyası: `logs/agent.log`

---

## Otomatik Başlatma (Windows)

1. `Win + R` → `shell:startup` yazın
2. `start.bat` dosyasının kısayolunu bu klasöre koyun

---

## Gelecekte Eklenebilecek Özellikler

- [ ] Ses kontrolü (volume up/down/mute)
- [ ] Zamanlanmış görevler
- [ ] Wake-on-LAN
- [ ] Windows Service olarak çalışma
- [ ] Web dashboard

---

## Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/yeni-ozellik`)
3. Commit atın (`git commit -m 'Yeni özellik eklendi'`)
4. Push yapın (`git push origin feature/yeni-ozellik`)
5. Pull Request açın

Katkılarınızda da yalnızca yasal ve etik kullanım amaçlı geliştirmeler beklenmektedir.

---

## Lisans

Bu proje [MIT License](LICENSE) altında lisanslanmıştır.

```
MIT License

Copyright (c) 2026 Remote PC Controller Contributors

Bu yazılım "olduğu gibi" sunulmaktadır. Yasal olmayan kullanımdan
doğacak tüm sorumluluk kullanıcıya aittir.
```

Tam metin için [LICENSE](LICENSE) dosyasına bakın.

---

## İletişim & Destek

Sorun bildirmek veya öneride bulunmak için GitHub Issues kullanın.

**Unutmayın:** Bu araç yalnızca kendi cihazlarınızı kendi telefonunuzdan yönetmek içindir. Başkalarının sistemlerine izinsiz erişmek yasadışıdır.
