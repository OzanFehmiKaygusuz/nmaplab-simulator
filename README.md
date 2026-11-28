# nmapLab Masaüstü — TLS/MITM & Kali Nmap Pratik Simülatörü

Ağ güvenliği, TLS/SSL sertifika doğrulama süreçleri ve Nmap keşif tekniklerini çevrimdışı, güvenli bir masaüstü laboratuvarında pratik etmek için geliştirilmiş Python (`tkinter`) uygulaması.

> **Geliştirme Notu:** Bu proje, ağ güvenliği ve sızma testi pratikleri kapsamında yapay zekâ desteği (AI-assisted development) ile geliştirilmiş ve test edilmiştir. Tüm hedefler ve çıktılar tamamen simüle edilmiştir; gerçek ağ taraması yapmaz.(ai ile yapılmıştır.)

## Özellikler

### 1. TLS Sertifika & MITM Akış Simülatörü
* **3 Etkileşimli Senaryo:** Geçerli Sertifika (TLS 1.3), Süresi Dolmuş Sertifika ve MITM + Uyarı Körlüğü.
* Adım adım paket inceleme, tıklanabilir düğümler, otomatik oynatma ve canlı **Şifreleme / Kimlik Doğrulama / Risk** durum göstergeleri.

### 2. Kali Linux Nmap 7.95 & `tcpdump` Laboratuvarı
* **4 Gerçekçi Sanal Hedef (`192.168.1.10`, `.20`, `.30`, `.40`):** Apache web sunucusu, Windows Server Active Directory DC, ICMP engelleyen sıkı `iptables` veritabanı sunucusu (`-Pn` gerektirir) ve süresi dolmuş SSL + anonim FTP barındıran eski sistem.
* **Nmap Motoru:** `-sS`, `-sT`, `-sU`, `-sA`, `-sN/-sF/-sX`, `-sn`, `-Pn`, `-sV`, `-sC`, `-O`, `-A`, `-p`, `-p-`, `-F`, `--reason`, `--open` desteği.
* **Canlı `tcpdump` & Paket Özeti:** Her tarama ve `ping` sonrasında arka plandaki SYN, SYN-ACK, ACK, RST, ICMP, UDP ve DROP trafiğini anlık görüntüler.

## Kurulum ve Çalıştırma

Ek Python paketi gerektirmez; yalnızca **Python 3** (yerleşik `tkinter`) yeterlidir.

```bash
git clone [https://github.com/OzanFehmiKaygusuz/nmaplab-simulator.git](https://github.com/OzanFehmiKaygusuz/nmaplab-simulator.git)
cd nmaplab-simulator
python siber_lab_app.py
```

* **Windows Hızlı Başlatma:** `BASLAT.bat` dosyasına çift tıklayın.
* **Tek Dosya `.exe` Derleme:** `EXE_OLUSTUR.bat` dosyasını çalıştırın (`dist/SiberLab.exe` oluşur).

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.
