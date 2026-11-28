#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SiberLab Masaüstü Simülatörü (v1.1)
- Modül 1: TLS Sertifika & MITM Etkileşimli Akış Simülatörü
- Modül 2: Kali Linux Nmap 7.95 & tcpdump Pratik Laboratuvarı
Sadece Python standart kütüphanesi (tkinter) kullanır, ek kurulum gerektirmez.
"""

import datetime
import platform
import random
import re
import time
import tkinter as tk
from tkinter import ttk

# ==============================================================================
# RENK PALETİ & ÇAPRAZ PLATFORM YAZI TİPLERİ
# ==============================================================================
BG_DARK = "#0d1117"
BG_PANEL = "#161b22"
BG_CARD = "#1c2128"
BG_TERM = "#0a0e14"
BORDER = "#30363d"
TEXT_MAIN = "#e6edf3"
TEXT_MUTED = "#8b949e"
ACCENT_BLUE = "#58a6ff"
ACCENT_GREEN = "#3fb950"
ACCENT_AMBER = "#d29922"
ACCENT_RED = "#f85149"
ACCENT_PURPLE = "#bc8cff"
ACCENT_CYAN = "#39c5cf"

_SYS = platform.system()
_UI_FAMILY = "Segoe UI" if _SYS == "Windows" else ("SF Pro Text" if _SYS == "Darwin" else "DejaVu Sans")
_MONO_FAMILY = "Consolas" if _SYS == "Windows" else ("Menlo" if _SYS == "Darwin" else "DejaVu Sans Mono")

FONT_UI = (_UI_FAMILY, 10)
FONT_UI_BOLD = (_UI_FAMILY, 10, "bold")
FONT_UI_SM = (_UI_FAMILY, 9)
FONT_TITLE = (_UI_FAMILY, 13, "bold")
FONT_MONO = (_MONO_FAMILY, 10)
FONT_MONO_BOLD = (_MONO_FAMILY, 10, "bold")
FONT_MONO_SM = (_MONO_FAMILY, 9)
FONT_MONO_SM_BOLD = (_MONO_FAMILY, 9, "bold")
FONT_MONO_XS = (_MONO_FAMILY, 8)
FONT_MONO_XS_BOLD = (_MONO_FAMILY, 8, "bold")

# ==============================================================================
# MODÜL 1 VERİSİ: TLS SERTİFİKA & MITM SENARYOLARI
# ==============================================================================
TLS_SCENARIOS = {
    "valid": {
        "tab_title": "1. Geçerli Sertifika (Normal Akış)",
        "subtitle": "Sertifika geçerlilik tarihleri (2025-2027) içinde ve güvenilir CA tarafından imzalanmış.",
        "summary": {
            "encryption": ("AKTİF (TLS 1.3)", ACCENT_GREEN),
            "identity": ("DOĞRULANDI (CA Onaylı)", ACCENT_GREEN),
            "risk": ("DÜŞÜK", ACCENT_GREEN),
        },
        "nodes": [
            {
                "id": 1,
                "title": "Tarayıcı",
                "short": "ClientHello",
                "role": "İstemci (192.168.1.5)",
                "status": "ok",
                "packet": "TLSv1.3 ClientHello | Desteklenen şifreler + SNI: web-prod.local",
                "edge_label": "ClientHello",
                "desc": (
                    "Tarayıcı, 443 numaralı porta TCP 3'lü el sıkışmasından hemen sonra "
                    "ClientHello paketini gönderir. Hangi TLS sürümlerini ve şifreleme "
                    "algoritmalarını (Cipher Suites) desteklediğini sunucuya bildirir."
                ),
            },
            {
                "id": 2,
                "title": "Web Sunucusu",
                "short": "Sertifika Gönderimi",
                "role": "Apache/2.4.52 (192.168.1.10:443)",
                "status": "ok",
                "packet": "ServerHello + X.509 Certificate (CN=web-prod.local | 2025-2027)",
                "edge_label": "X.509 + Açık Anahtar",
                "desc": (
                    "Sunucu kendi dijital kimlik kartını (X.509 sertifikası) ve açık anahtarını "
                    "gönderir. Sertifikada alan adı (commonName=web-prod.local), geçerlilik tarihleri "
                    "ve Sertifika Otoritesi (CA) imzası yer alır."
                ),
            },
            {
                "id": 3,
                "title": "Tarih & CA Doğrulaması",
                "short": "ONAYLANDI",
                "role": "Tarayıcı Güven Motoru",
                "status": "ok",
                "packet": "Check: NotBefore <= Şimdi <= NotAfter [OK] | CA İmzası [OK]",
                "edge_label": "Doğrulama Başarılı",
                "desc": (
                    "Tarayıcı 3 kritik kontrol yapar: (1) Sertifika süresi geçerli mi? "
                    "(2) Alan adı eşleşiyor mu? (3) Sertifika, işletim sisteminin güvendiği "
                    "bir CA tarafından imzalanmış mı? Üçü de geçerlidir."
                ),
            },
            {
                "id": 4,
                "title": "Anahtar Değişimi",
                "short": "TLS 1.3 Tüneli",
                "role": "ECDHE Key Exchange",
                "status": "ok",
                "packet": "Key Share (X25519) -> Simetrik Oturum Anahtarı (AES-256-GCM)",
                "edge_label": "Şifreli Oturum",
                "desc": (
                    "İstemci ve sunucu ortak bir oturum anahtarı türetir. Bundan sonra "
                    "gönderilen tüm HTTP istekleri, parolalar ve çerezler AES-256-GCM ile "
                    "şifrelenerek iletilir."
                ),
            },
            {
                "id": 5,
                "title": "Güvenli Bağlantı",
                "short": "Kilit Simgesi",
                "role": "HTTPS Aktif",
                "status": "ok",
                "packet": "HTTP/2 over TLS 1.3 | Gizlilik + Bütünlük + Kimlik Tamam",
                "edge_label": "",
                "desc": (
                    "Adres çubuğunda kilit simgesi görünür. Aynı ağdaki bir saldırgan "
                    "trafiği Wireshark veya tcpdump ile yakalasa bile yalnızca anlamsız "
                    "şifreli baytlar görür."
                ),
            },
        ],
    },
    "expired": {
        "tab_title": "2. Süresi Dolmuş Sertifika",
        "subtitle": "Sistem yöneticisi sertifikayı yenilemeyi unutmuş (Not valid after tarihi geçmiş).",
        "summary": {
            "encryption": ("HÂLÂ AKTİF (Anahtar Sağlam)", ACCENT_GREEN),
            "identity": ("DOĞRULANAMADI (Tarih Geçmiş)", ACCENT_AMBER),
            "risk": ("ORTA — Uyarı Körlüğü Başlar", ACCENT_AMBER),
        },
        "nodes": [
            {
                "id": 1,
                "title": "Tarayıcı",
                "short": "ClientHello",
                "role": "İstemci (192.168.1.5)",
                "status": "ok",
                "packet": "TLSv1.3 ClientHello | SNI: legacy-ftp.local",
                "edge_label": "ClientHello",
                "desc": (
                    "Tarayıcı normal şekilde HTTPS bağlantısı başlatır. Bu aşamada "
                    "sertifikanın süresinin dolduğunu henüz bilmez."
                ),
            },
            {
                "id": 2,
                "title": "Web Sunucusu",
                "short": "Eski Sertifika",
                "role": "192.168.1.40:443",
                "status": "warn",
                "packet": "X.509 Cert | Not valid after: 2024-05-01 (SÜRESİ DOLMUŞ)",
                "edge_label": "Süresi Dolmuş Cert",
                "desc": (
                    "Sunucu hâlâ eski sertifikayı gönderir. Kriptografik anahtarlar "
                    "matematiksel olarak bozulmamıştır; yani şifreleme mekanizması "
                    "çalışmaya devam edebilir ancak geçerlilik tarihi geçmiştir."
                ),
            },
            {
                "id": 3,
                "title": "Tarih & CA Doğrulaması",
                "short": "TARİH HATASI",
                "role": "Tarayıcı Güven Motoru",
                "status": "fail",
                "packet": "ERR_CERT_DATE_INVALID | Sistem saati > NotAfter",
                "edge_label": "Doğrulama Reddedildi",
                "desc": (
                    "Tarayıcı sertifikanın 'Not valid after' tarihinin geçtiğini yakalar. "
                    "Otomatik API istemcileri, curl (varsayılan) ve mobil uygulamalar "
                    "bağlantıyı bu noktada doğrudan keser -> Hizmet kesintisi oluşur."
                ),
            },
            {
                "id": 4,
                "title": "Tarayıcı Uyarısı",
                "short": "Bağlantınız Gizli Değil",
                "role": "Kırmızı Uyarı Ekranı",
                "status": "warn",
                "packet": "NET::ERR_CERT_DATE_INVALID -> Kullanıcı onayı bekleniyor",
                "edge_label": "Gelişmiş -> Devam Et",
                "desc": (
                    "Kullanıcının karşısına kırmızı uyarı çıkar. 'IT yine yenilemeyi "
                    "unutmuş' diye düşünen çalışanlar, 'Gelişmiş -> Yine de devam et' "
                    "butonuna tıklamaya alışır."
                ),
            },
            {
                "id": 5,
                "title": "Devam Edilirse",
                "short": "Şifreli ama Zayıf Alışkanlık",
                "role": "Dolaylı Risk",
                "status": "warn",
                "packet": "Trafik hâlâ şifreli | Pentester Notu: Bakımsız sistem + Uyarı körlüğü!",
                "edge_label": "",
                "desc": (
                    "Kritik gerçek: Tarih geçince kilit kendiliğinden açılmaz ve trafik "
                    "düz metne dönmez. Ancak (1) kullanıcılar kırmızı uyarıyı görmezden "
                    "gelmeye alışır ve (2) pentester bu sistemin yamalarının da unutulmuş "
                    "olabileceğini anlar."
                ),
            },
        ],
    },
    "mitm": {
        "tab_title": "3. MITM + Uyarı Körlüğü",
        "subtitle": "Aynı ağdaki saldırgan, kullanıcıların sertifika uyarısına alışmasından yararlanır.",
        "summary": {
            "encryption": ("SALDIRGAN ÇÖZÜYOR (MITM)", ACCENT_RED),
            "identity": ("SAHTE SERTİFİKA", ACCENT_RED),
            "risk": ("KRİTİK — Şifreler Okunuyor", ACCENT_RED),
        },
        "nodes": [
            {
                "id": 1,
                "title": "Tarayıcı",
                "short": "ClientHello",
                "role": "Kurban (192.168.1.5)",
                "status": "ok",
                "packet": "TLS ClientHello -> Gateway sanılan saldırgana gider (ARP Spoof)",
                "edge_label": "Yakalanan Trafik",
                "desc": (
                    "Kurban siteye girmek ister. Ancak aynı yerel ağdaki (örneğin ortak "
                    "Wi-Fi veya ofis ağı) saldırgan ARP Spoofing / DNS zehirleme ile "
                    "trafiği kendi üzerine yönlendirmiştir."
                ),
            },
            {
                "id": 2,
                "title": "Ağdaki Saldırgan",
                "short": "Sahte Sertifika Sunar",
                "role": "MITM Proxy (mitmproxy / Bettercap)",
                "status": "fail",
                "packet": "Self-Signed Cert (CN=web-prod.local) | Saldırganın Anahtarı",
                "edge_label": "Sahte X.509",
                "desc": (
                    "Saldırgan gerçek sunucunun özel anahtarına sahip değildir. Bu yüzden "
                    "kendi ürettiği sahte (self-signed) bir sertifikayı kurbana sunar; "
                    "arka planda ise gerçek sunucuyla ayrı bir TLS bağlantısı açar."
                ),
            },
            {
                "id": 3,
                "title": "CA Doğrulaması",
                "short": "GÜVENİLMEYEN CA",
                "role": "Tarayıcı Güven Motoru",
                "status": "fail",
                "packet": "ERR_CERT_AUTHORITY_INVALID | İmza hiçbir kök CA ile eşleşmedi!",
                "edge_label": "Kritik Uyarı",
                "desc": (
                    "Tarayıcı sahte sertifikayı anında fark eder çünkü güvenilir bir "
                    "Sertifika Otoritesi (CA) tarafından imzalanmamıştır."
                ),
            },
            {
                "id": 4,
                "title": "Tarayıcı Uyarısı",
                "short": "Aynı Kırmızı Ekran",
                "role": "Görsel Olarak Benzer Uyarı",
                "status": "fail",
                "packet": "Bağlantınız gizli değil (ERR_CERT_AUTHORITY_INVALID)",
                "edge_label": "Alışkanlıkla Tıklar",
                "desc": (
                    "Normal kullanıcı için bu ekran, süresi dolmuş sertifika uyarısıyla "
                    "neredeyse birebir aynı görünür. Küçük hata kodunu kimse okumaz."
                ),
            },
            {
                "id": 5,
                "title": "Uyarı Körlüğü",
                "short": "'Devam Et' Tıklaması",
                "role": "İnsan Faktörü",
                "status": "fail",
                "packet": "Kullanıcı: 'IT yine sertifikayı yenilememiş' -> İstisna ekledi",
                "edge_label": "Saldırgana Güvenildi",
                "desc": (
                    "Daha önce süresi dolmuş sertifikalar yüzünden uyarı geçmeye alışan "
                    "kullanıcı, düşünmeden 'Yine de devam et' butonuna basar ve "
                    "saldırganın anahtarıyla şifreli tünel kurar."
                ),
            },
            {
                "id": 6,
                "title": "Trafik Çözüldü!",
                "short": "Şifre & Çerez Çalındı",
                "role": "MITM Başarılı",
                "status": "fail",
                "packet": "POST /login user=admin&pass=Siber2026! [DÜZ METİN OKUNDU]",
                "edge_label": "",
                "desc": (
                    "Saldırgan kurbanla kendi arasındaki TLS tünelini çözer, kullanıcı adı, "
                    "parola ve oturum çerezlerini (Session Cookie) düz metin olarak okur "
                    "ve trafiği gerçek sunucuya ileterek fark edilmeden ortada kalır."
                ),
            },
        ],
    },
}

# ==============================================================================
# MODÜL 2 VERİSİ: SANAL HEDEF AĞI & NMAP MOTORU
# ==============================================================================
ATTACKER_IP = "192.168.1.5"

TARGETS = {
    "192.168.1.10": {
        "hostname": "web-prod.local",
        "mac": "00:0C:29:4A:11:8F (VMware)",
        "os": "Linux 5.15 (Ubuntu 22.04 LTS)",
        "os_cpe": "cpe:/o:linux:linux_kernel:5.15",
        "ttl": 64,
        "icmp_allowed": True,
        "firewall": "Minimal (Varsayılan kapalı portlar RST döner)",
        "ports": {
            22: {
                "proto": "tcp",
                "state": "open",
                "service": "ssh",
                "version": "OpenSSH 8.9p1 Ubuntu 3ubuntu0.6 (Ubuntu Linux; protocol 2.0)",
                "scripts": [
                    "| ssh-hostkey:",
                    "|   3072 a1:2b:3c:4d:5e:6f:70:81:92:a3:b4:c5:d6:e7:f8:09 (RSA)",
                    "|   256 12:34:56:78:9a:bc:de:f0:11:22:33:44:55:66:77:88 (ECDSA)",
                    "|_  256 fe:dc:ba:98:76:54:32:10:aa:bb:cc:dd:ee:ff:00:11 (ED25519)",
                ],
            },
            80: {
                "proto": "tcp",
                "state": "open",
                "service": "http",
                "version": "Apache httpd 2.4.52 ((Ubuntu))",
                "scripts": [
                    "|_http-server-header: Apache/2.4.52 (Ubuntu)",
                    "|_http-title: Web Production Portal",
                ],
            },
            443: {
                "proto": "tcp",
                "state": "open",
                "service": "ssl/http",
                "version": "Apache httpd 2.4.52 ((Ubuntu))",
                "scripts": [
                    "|_http-server-header: Apache/2.4.52 (Ubuntu)",
                    "|_http-title: Web Production Portal",
                    "| ssl-cert: Subject: commonName=web-prod.local",
                    "| Not valid before: 2025-02-10T00:00:00",
                    "|_Not valid after:  2027-02-10T23:59:59",
                ],
            },
            3306: {
                "proto": "tcp",
                "state": "filtered",
                "service": "mysql",
                "version": "",
                "scripts": [],
            },
            53: {
                "proto": "udp",
                "state": "open|filtered",
                "service": "domain",
                "version": "ISC BIND 9.18.18",
                "scripts": [],
            },
        },
    },
    "192.168.1.20": {
        "hostname": "dc01.corp.local",
        "mac": "00:50:56:9B:22:1C (VMware)",
        "os": "Microsoft Windows Server 2019 (10.0.17763)",
        "os_cpe": "cpe:/o:microsoft:windows_server_2019",
        "ttl": 128,
        "icmp_allowed": True,
        "firewall": "Windows Defender Firewall (Bazı portlar DROP)",
        "ports": {
            53: {
                "proto": "tcp",
                "state": "open",
                "service": "domain",
                "version": "Simple DNS Plus",
                "scripts": [],
            },
            88: {
                "proto": "tcp",
                "state": "open",
                "service": "kerberos-sec",
                "version": "Microsoft Windows Kerberos",
                "scripts": [],
            },
            135: {
                "proto": "tcp",
                "state": "open",
                "service": "msrpc",
                "version": "Microsoft Windows RPC",
                "scripts": [],
            },
            139: {
                "proto": "tcp",
                "state": "open",
                "service": "netbios-ssn",
                "version": "Microsoft Windows netbios-ssn",
                "scripts": [],
            },
            389: {
                "proto": "tcp",
                "state": "open",
                "service": "ldap",
                "version": "Microsoft Windows Active Directory LDAP (Domain: corp.local)",
                "scripts": [],
            },
            445: {
                "proto": "tcp",
                "state": "open",
                "service": "microsoft-ds",
                "version": "Windows Server 2019 Standard 17763 microsoft-ds",
                "scripts": [
                    "| smb-os-discovery:",
                    "|   OS: Windows Server 2019 Standard 17763",
                    "|   Computer name: DC01",
                    "|_  Domain name: corp.local",
                    "| smb2-security-mode:",
                    "|_  3:1:1: Message signing enabled and required",
                ],
            },
            3389: {
                "proto": "tcp",
                "state": "open",
                "service": "ms-wbt-server",
                "version": "Microsoft Terminal Services",
                "scripts": [
                    "| ssl-cert: Subject: commonName=DC01.corp.local",
                    "| Not valid before: 2026-06-15T00:00:00",
                    "|_Not valid after:  2027-06-15T00:00:00",
                ],
            },
            161: {
                "proto": "udp",
                "state": "open",
                "service": "snmp",
                "version": "SNMPv1 server (public)",
                "scripts": [],
            },
        },
    },
    "192.168.1.30": {
        "hostname": "fw-db.internal",
        "mac": "08:00:27:7E:51:AA (Oracle VirtualBox)",
        "os": "Linux 6.1 (Debian 12)",
        "os_cpe": "cpe:/o:linux:linux_kernel:6.1",
        "ttl": 64,
        "icmp_allowed": False,
        "firewall": "Sıkı iptables: ICMP DROP! Varsayılan kapalı portlar DROP (filtered)",
        "ports": {
            2222: {
                "proto": "tcp",
                "state": "open",
                "service": "ssh",
                "version": "OpenSSH 9.2p1 Debian 2+deb12u2",
                "scripts": [
                    "| ssh-hostkey:",
                    "|_  256 77:88:99:aa:bb:cc:dd:ee:ff:00:11:22:33:44:55:66 (ED25519)",
                ],
            },
            5432: {
                "proto": "tcp",
                "state": "open",
                "service": "postgresql",
                "version": "PostgreSQL DB 15.6",
                "scripts": [
                    "| ssl-cert: Subject: commonName=fw-db.internal",
                    "| Not valid before: 2025-06-01T00:00:00",
                    "|_Not valid after:  2027-06-01T00:00:00",
                ],
            },
            8080: {
                "proto": "tcp",
                "state": "filtered",
                "service": "http-proxy",
                "version": "",
                "scripts": [],
            },
            123: {
                "proto": "udp",
                "state": "open",
                "service": "ntp",
                "version": "NTP v4",
                "scripts": [],
            },
        },
    },
    "192.168.1.40": {
        "hostname": "legacy-ftp.local",
        "mac": "52:54:00:3A:90:12 (QEMU/KVM)",
        "os": "Linux 4.19 (Debian 10 Buster)",
        "os_cpe": "cpe:/o:linux:linux_kernel:4.19",
        "ttl": 64,
        "icmp_allowed": True,
        "firewall": "Yok (Eski, bakımsız sistem — Süresi dolmuş SSL sertifikası)",
        "ports": {
            21: {
                "proto": "tcp",
                "state": "open",
                "service": "ftp",
                "version": "vsftpd 2.3.4",
                "scripts": [
                    "| ftp-anon: Anonymous FTP login allowed (FTP code 230)",
                    "|_-rw-r--r--    1 0        0             412 backup_notes.txt",
                ],
            },
            23: {
                "proto": "tcp",
                "state": "open",
                "service": "telnet",
                "version": "Linux telnetd",
                "scripts": [],
            },
            443: {
                "proto": "tcp",
                "state": "open",
                "service": "ssl/http",
                "version": "nginx 1.14.2",
                "scripts": [
                    "|_http-server-header: nginx/1.14.2",
                    "|_http-title: Legacy Admin Panel",
                    "| ssl-cert: Subject: commonName=legacy-ftp.local",
                    "| Not valid before: 2022-05-01T00:00:00",
                    "|_Not valid after:  2024-05-01T23:59:59",
                ],
            },
        },
    },
}

COMMON_PORTS_TCP = [21, 22, 23, 25, 53, 80, 88, 110, 135, 139, 143, 389, 443, 445, 1433, 2222, 3306, 3389, 5432, 8080, 8443]
COMMON_PORTS_UDP = [53, 67, 68, 69, 123, 161, 162, 500, 514]
PORT_NAMES = {
    21: "ftp", 22: "ssh", 23: "telnet", 25: "smtp", 53: "domain", 80: "http",
    88: "kerberos-sec", 110: "pop3", 123: "ntp", 135: "msrpc", 139: "netbios-ssn",
    143: "imap", 161: "snmp", 389: "ldap", 443: "https", 445: "microsoft-ds",
    1433: "ms-sql-s", 2222: "EtherNetIP-1", 3306: "mysql", 3389: "ms-wbt-server",
    5432: "postgresql", 8080: "http-proxy", 8443: "https-alt",
}


def resolve_host_token(token):
    """IP veya /etc/hosts hostname değerini hedef IP'ye çözümler."""
    if token in TARGETS:
        return token
    low = token.lower()
    for ip, info in TARGETS.items():
        if info["hostname"].lower() == low:
            return ip
    return None


def parse_port_spec(spec):
    """-p argümanını (örn. 22,80,443 veya 1-1000) ayrıştırır; (ports, error_msg) döner."""
    ports = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            bounds = part.split("-", 1)
            if (bounds[0] and not bounds[0].isdigit()) or (bounds[1] and not bounds[1].isdigit()):
                return [], f"Geçersiz port aralığı: '{part}'"
            start = int(bounds[0]) if bounds[0] else 1
            end = int(bounds[1]) if bounds[1] else 65535
            if start < 1 or end > 65535 or start > end:
                return [], f"Port aralığı 1-65535 içinde ve küçükten büyüğe olmalı: '{part}'"
            if end - start > 100:
                known = set(COMMON_PORTS_TCP + COMMON_PORTS_UDP)
                for t in TARGETS.values():
                    known.update(t["ports"].keys())
                ports.extend(sorted(p for p in known if start <= p <= end))
            else:
                ports.extend(range(start, end + 1))
        elif part.isdigit():
            p = int(part)
            if 1 <= p <= 65535:
                ports.append(p)
            else:
                return [], f"Port 1-65535 aralığında olmalı: '{part}'"
        else:
            return [], f"Geçersiz port değeri: '{part}'"

    if not ports:
        return [], f"Geçerli port bulunamadı: '{spec}'"
    return sorted(set(ports)), None


def run_nmap_simulation(cmd_str):
    """Nmap komutunu ayrıştırır ve (stdout_text, tcpdump_lines, packet_summary_dict) döndürür."""
    tokens = cmd_str.strip().split()
    if not tokens or tokens[0] != "nmap":
        return "Hata: Geçersiz nmap komutu.", [], {}

    args = tokens[1:]
    if not args or "-h" in args or "--help" in args:
        help_txt = (
            "Nmap 7.95 ( https://nmap.org ) - SiberLab Simülatör Motoru\n"
            "Kullanım: nmap [Tarama Türü] [Seçenekler] {hedef}\n"
            "HEDEF ÖRNEKLERİ:\n"
            "  192.168.1.10, 192.168.1.20, 192.168.1.30, 192.168.1.40, 192.168.1.0/24\n"
            "TARAMA TÜRLERİ:\n"
            "  -sS / -sT / -sA / -sN / -sF / -sX : TCP SYN / Connect / ACK / Null / FIN / Xmas\n"
            "  -sU : UDP Taraması\n"
            "  -sn : Sadece Ping taraması (Port taraması kapalı)\n"
            "KEŞİF VE DETAY:\n"
            "  -Pn : Host keşfini atla (ICMP engelleyen 192.168.1.30 için şart!)\n"
            "  -sV : Servis sürüm tespiti\n"
            "  -sC : Varsayılan NSE scriptleri (SSL sertifika, HTTP başlık, FTP anon, SMB)\n"
            "  -O  : İşletim sistemi tespiti\n"
            "  -A  : Agresif tarama (-O -sV -sC birlikte)\n"
            "  -p <portlar> / -p- / -F : Port seçimi\n"
            "  --reason / --open / -v : Ek detay bayrakları\n"
        )
        return help_txt, [], {}

    scan_type = "sS"
    flags = {
        "Pn": False, "sV": False, "sC": False, "O": False, "A": False,
        "sn": False, "reason": False, "open_only": False, "verbose": False,
        "fast": False, "all_ports": False, "timing": "T3",
    }
    custom_ports = None
    target_tokens = []

    i = 0
    while i < len(args):
        a = args[i]
        if a == "-p":
            if i + 1 >= len(args):
                return "Hata: -p bayrağından sonra port belirtilmelidir. Örnek: -p 22,80,443", [], {}
            parsed_ports, err = parse_port_spec(args[i + 1])
            if err:
                return f"Hata: {err}", [], {}
            custom_ports = parsed_ports
            i += 2
            continue
        elif a.startswith("-p") and len(a) > 2:
            if a == "-p-":
                flags["all_ports"] = True
            else:
                parsed_ports, err = parse_port_spec(a[2:])
                if err:
                    return f"Hata: {err}", [], {}
                custom_ports = parsed_ports
        elif a == "--top-ports":
            if i + 1 < len(args):
                flags["fast"] = True
                i += 2
                continue
        elif a == "-Pn":
            flags["Pn"] = True
        elif a == "-sn":
            flags["sn"] = True
        elif a == "-sV":
            flags["sV"] = True
        elif a == "-sC":
            flags["sC"] = True
        elif a == "-O":
            flags["O"] = True
        elif a == "-A":
            flags["A"] = True
            flags["O"] = True
            flags["sV"] = True
            flags["sC"] = True
        elif a == "-F":
            flags["fast"] = True
        elif a == "--reason":
            flags["reason"] = True
        elif a == "--open":
            flags["open_only"] = True
        elif a in ("-v", "-vv"):
            flags["verbose"] = True
        elif re.match(r"^-T[0-5]$", a):
            flags["timing"] = a[1:]
        elif a in ("-sS", "-sT", "-sU", "-sA", "-sN", "-sF", "-sX"):
            scan_type = a[1:]
        elif a.startswith("-s") and len(a) > 3:
            rest = a[2:]
            for ch in ("T", "U", "A", "N", "F", "X", "S"):
                if ch in rest:
                    scan_type = "s" + ch
                    break
            if "V" in rest:
                flags["sV"] = True
            if "C" in rest:
                flags["sC"] = True
        elif a.startswith("-"):
            pass
        else:
            target_tokens.append(a)
        i += 1

    # Hedefleri çöz ve tekrarları kaldır
    resolved_ips = []
    seen = set()
    is_subnet_scan = False
    for tok in target_tokens:
        if tok in ("192.168.1.0/24", "192.168.1.*"):
            is_subnet_scan = True
            for ip in sorted(TARGETS.keys()):
                if ip not in seen:
                    resolved_ips.append(ip)
                    seen.add(ip)
        else:
            resolved = resolve_host_token(tok) or tok
            if resolved not in seen:
                resolved_ips.append(resolved)
                seen.add(resolved)

    if not resolved_ips:
        return "Hata: Hedef IP belirtilmedi. Örnek: nmap -sS -sV -sC 192.168.1.10", [], {}

    now = datetime.datetime.now().astimezone()
    ts_str = now.strftime("%Y-%m-%d %H:%M %Z").strip()
    out_lines = [f"Starting Nmap 7.95 ( https://nmap.org ) at {ts_str}"]
    tcpdump = []
    stats = {
        "SYN": 0, "SYN-ACK": 0, "ACK": 0, "RST": 0,
        "ICMP": 0, "UDP": 0, "DROP": 0, "OTHER": 0,
        "scan_type": "Ping (-sn)" if flags["sn"] else f"-{scan_type}",
        "note": "",
    }
    base_time = time.time()
    pkt_idx = 0
    expired_cert_detected = False

    def add_pkt(direction_src, direction_dst, proto_info):
        nonlocal pkt_idx
        pkt_idx += 1
        t = datetime.datetime.fromtimestamp(base_time + pkt_idx * 0.012)
        t_s = t.strftime("%H:%M:%S.%f")[:-3]
        tcpdump.append(f"{t_s} IP {direction_src} > {direction_dst}: {proto_info}")

    hosts_up = 0
    for ip in resolved_ips:
        if ip not in TARGETS:
            out_lines.append(f"Failed to resolve \"{ip}\" veya hedef erişilemez (0 hosts up).")
            add_pkt(ATTACKER_IP, ip, "ICMP echo request, id 1337, seq 1")
            add_pkt(ip, ATTACKER_IP, "[NO REPLY / UNREACHABLE]")
            stats["ICMP"] += 1
            stats["DROP"] += 1
            continue

        host = TARGETS[ip]
        if not flags["Pn"]:
            add_pkt(ATTACKER_IP, ip, "ICMP echo request, id 4210, seq 1, length 8")
            stats["ICMP"] += 1
            if host["icmp_allowed"]:
                add_pkt(ip, ATTACKER_IP, "ICMP echo reply, id 4210, seq 1, length 8")
                stats["ICMP"] += 1
            else:
                add_pkt(ip, ATTACKER_IP, "[DROPPED by iptables - ICMP cevabı yok]")
                stats["DROP"] += 1
                if not is_subnet_scan:
                    out_lines.append(
                        f"Note: Host seems down ({ip}). If it is really up, but blocking our ping probes, try -Pn"
                    )
                continue

        hosts_up += 1
        out_lines.append(f"Nmap scan report for {host['hostname']} ({ip})")
        latency = round(random.uniform(0.0008, 0.0042), 4)
        reason_host = " (received user-set)" if flags["Pn"] else " (received echo-reply)"
        out_lines.append(f"Host is up{reason_host if flags['reason'] else ''} ({latency}s latency).")

        if flags["sn"]:
            out_lines.append(f"MAC Address: {host['mac']}")
            out_lines.append("")
            continue

        proto_target = "udp" if scan_type == "sU" else "tcp"
        if custom_ports is not None:
            scan_ports = custom_ports
            nominal_total = len(scan_ports)
        elif flags["fast"]:
            scan_ports = (
                COMMON_PORTS_UDP[:5]
                if proto_target == "udp"
                else [21, 22, 23, 53, 80, 139, 443, 445, 3306, 3389, 8080]
            )
            nominal_total = 100
        elif flags["all_ports"]:
            all_p = set(COMMON_PORTS_UDP if proto_target == "udp" else COMMON_PORTS_TCP)
            all_p.update(p for p, d in host["ports"].items() if d["proto"] == proto_target)
            scan_ports = sorted(all_p)
            nominal_total = 65535
        else:
            default_p = set(COMMON_PORTS_UDP if proto_target == "udp" else COMMON_PORTS_TCP)
            default_p.update(p for p, d in host["ports"].items() if d["proto"] == proto_target)
            scan_ports = sorted(default_p)
            nominal_total = 1000

        shown_rows = []
        closed_count = 0
        filtered_count = 0

        for port in scan_ports:
            src_port = random.randint(41000, 61000)
            pinfo = host["ports"].get(port)
            if pinfo and pinfo["proto"] == proto_target:
                actual_state = pinfo["state"]
                svc = pinfo["service"]
                ver = pinfo["version"]
                scripts = pinfo["scripts"]
            else:
                actual_state = "filtered" if ip == "192.168.1.30" else "closed"
                svc = PORT_NAMES.get(port, "unknown")
                ver = ""
                scripts = []

            reason = ""
            reported_state = actual_state

            if scan_type == "sS":
                add_pkt(f"{ATTACKER_IP}.{src_port}", f"{ip}.{port}", "Flags [S], seq 1000, win 1024, length 0")
                stats["SYN"] += 1
                if actual_state == "open":
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "Flags [S.], seq 5000, ack 1001, win 64240")
                    add_pkt(f"{ATTACKER_IP}.{src_port}", f"{ip}.{port}", "Flags [R], seq 1001, win 0  [Half-open RST]")
                    stats["SYN-ACK"] += 1
                    stats["RST"] += 1
                    reason = "syn-ack"
                elif actual_state == "closed":
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "Flags [R.], seq 0, ack 1001, win 0")
                    stats["RST"] += 1
                    reason = "reset"
                else:
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "[DROPPED / NO RESPONSE]")
                    stats["DROP"] += 1
                    reason = "no-response"

            elif scan_type == "sT":
                add_pkt(f"{ATTACKER_IP}.{src_port}", f"{ip}.{port}", "Flags [S], seq 2000, win 64240")
                stats["SYN"] += 1
                if actual_state == "open":
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "Flags [S.], seq 7000, ack 2001")
                    add_pkt(f"{ATTACKER_IP}.{src_port}", f"{ip}.{port}", "Flags [.], ack 7001  [3-Way Handshake]")
                    add_pkt(f"{ATTACKER_IP}.{src_port}", f"{ip}.{port}", "Flags [R.], seq 2001, ack 7001")
                    stats["SYN-ACK"] += 1
                    stats["ACK"] += 1
                    stats["RST"] += 1
                    reason = "syn-ack"
                elif actual_state == "closed":
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "Flags [R.], ack 2001")
                    stats["RST"] += 1
                    reason = "conn-refused"
                else:
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "[TIMEOUT / DROPPED]")
                    stats["DROP"] += 1
                    reason = "no-response"

            elif scan_type == "sA":
                add_pkt(f"{ATTACKER_IP}.{src_port}", f"{ip}.{port}", "Flags [.], ack 1, win 1024  [ACK Firewall Probe]")
                stats["ACK"] += 1
                if actual_state == "filtered":
                    reported_state = "filtered"
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "[DROPPED by Firewall]")
                    stats["DROP"] += 1
                    reason = "no-response"
                else:
                    reported_state = "unfiltered"
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "Flags [R], seq 0, win 0")
                    stats["RST"] += 1
                    reason = "reset"

            elif scan_type in ("sN", "sF", "sX"):
                flag_map = {"sN": "[none]", "sF": "[F]", "sX": "[FPU]"}
                add_pkt(f"{ATTACKER_IP}.{src_port}", f"{ip}.{port}", f"Flags {flag_map[scan_type]}, win 1024")
                stats["OTHER"] += 1
                if actual_state == "closed":
                    reported_state = "closed"
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "Flags [R.], ack 1")
                    stats["RST"] += 1
                    reason = "reset"
                else:
                    reported_state = "open|filtered"
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "[NO REPLY]")
                    stats["DROP"] += 1
                    reason = "no-response"

            elif scan_type == "sU":
                add_pkt(f"{ATTACKER_IP}.{src_port}", f"{ip}.{port}", "UDP, length 0")
                stats["UDP"] += 1
                if actual_state == "open":
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "UDP, length 24 [Service Reply]")
                    stats["UDP"] += 1
                    reason = "udp-response"
                elif actual_state == "closed":
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "ICMP port unreachable")
                    stats["ICMP"] += 1
                    reason = "port-unreach"
                else:
                    reported_state = "open|filtered"
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port}", "[NO REPLY]")
                    stats["DROP"] += 1
                    reason = "no-response"

            if reported_state == "closed" and custom_ports is None:
                closed_count += 1
                continue
            if reported_state == "filtered" and custom_ports is None and ip == "192.168.1.30" and port not in host["ports"]:
                filtered_count += 1
                continue
            if flags["open_only"] and "open" not in reported_state:
                continue

            # Servis/Script taraması paketleri (protokole uygun!)
            if "open" in reported_state and (flags["sV"] or flags["sC"]):
                if proto_target == "udp":
                    add_pkt(f"{ATTACKER_IP}.{src_port+1}", f"{ip}.{port}", "UDP, length 32 [Service/NSE Probe]")
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port+1}", "UDP, length 68 [UDP Service Banner]")
                    stats["UDP"] += 2
                else:
                    add_pkt(f"{ATTACKER_IP}.{src_port+1}", f"{ip}.{port}", "Flags [P.], seq 1:45 [Banner/NSE Probe]")
                    add_pkt(f"{ip}.{port}", f"{ATTACKER_IP}.{src_port+1}", "Flags [P.], seq 1:128 [Service Banner / Cert]")
                    stats["ACK"] += 2

                if flags["sC"] and any("2024-05-01" in s for s in scripts):
                    expired_cert_detected = True

            shown_rows.append((f"{port}/{proto_target}", reported_state, reason, svc, ver, scripts))

        # Gerçekçi "Not shown" sayısı (örn. -p- için 65535 - gösterilen portlar)
        hidden_nominal = max(0, nominal_total - len(shown_rows))
        if closed_count > 0:
            shown_closed = hidden_nominal if custom_ports is None else closed_count
            out_lines.append(f"Not shown: {shown_closed} closed {proto_target} ports (reset)")
        if filtered_count > 0:
            shown_filt = hidden_nominal if custom_ports is None else filtered_count
            out_lines.append(f"Not shown: {shown_filt} filtered {proto_target} ports (no-response)")

        if shown_rows:
            if flags["reason"] and flags["sV"]:
                out_lines.append(f"{'PORT':<10} {'STATE':<14} {'SERVICE':<15} {'REASON':<14} VERSION")
            elif flags["reason"]:
                out_lines.append(f"{'PORT':<10} {'STATE':<14} {'SERVICE':<15} REASON")
            elif flags["sV"]:
                out_lines.append(f"{'PORT':<10} {'STATE':<14} {'SERVICE':<15} VERSION")
            else:
                out_lines.append(f"{'PORT':<10} {'STATE':<14} SERVICE")

            for p_col, st_col, rsn, svc, ver, scripts in shown_rows:
                v_str = ver if (flags["sV"] and "open" in st_col) else ""
                if flags["reason"] and flags["sV"]:
                    out_lines.append(f"{p_col:<10} {st_col:<14} {svc:<15} {rsn:<14} {v_str}".rstrip())
                elif flags["reason"]:
                    out_lines.append(f"{p_col:<10} {st_col:<14} {svc:<15} {rsn}".rstrip())
                elif flags["sV"]:
                    out_lines.append(f"{p_col:<10} {st_col:<14} {svc:<15} {v_str}".rstrip())
                else:
                    out_lines.append(f"{p_col:<10} {st_col:<14} {svc}".rstrip())

                if flags["sC"] and scripts and "open" in st_col:
                    for sc in scripts:
                        out_lines.append(sc)
        else:
            out_lines.append("All scanned ports are closed or filtered.")

        out_lines.append(f"MAC Address: {host['mac']}")
        if flags["O"]:
            out_lines.append(f"OS details: {host['os']} (TTL={host['ttl']})")
            out_lines.append(f"OS CPE: {host['os_cpe']}")
        out_lines.append("")

    elapsed = round(random.uniform(0.45, 2.85), 2)
    out_lines.append(
        f"Nmap done: {len(resolved_ips)} IP address(es) ({hosts_up} host(s) up) scanned in {elapsed} seconds"
    )

    if flags["sn"]:
        stats["note"] = "Sadece ICMP Echo Request (Ping) ile cihazların ayakta olup olmadığı kontrol edildi; port taraması yapılmadı."
    elif scan_type == "sS":
        stats["note"] = "SYN Stealth (-sS): SYN gönderildi -> Açık porttan SYN-ACK gelince el sıkışmayı tamamlamadan RST ile kapatıldı."
    elif scan_type == "sT":
        stats["note"] = "TCP Connect (-sT): Açık portlarda tam 3'lü el sıkışma (SYN -> SYN-ACK -> ACK) tamamlandı. Loglarda daha görünürdür."
    elif scan_type == "sA":
        stats["note"] = "ACK Taraması (-sA): Portun açık/kapalı olduğunu değil, güvenlik duvarının paketi düşürüp (filtered) düşürmediğini ölçer."
    elif scan_type == "sU":
        stats["note"] = "UDP Taraması (-sU): Bağlantısız UDP paketleri gönderildi; kapalı portlar ICMP Port Unreachable döner."
    else:
        stats["note"] = f"Özel TCP bayrak taraması (-{scan_type}): Kapalı portlar RST dönerken, açık veya filtrelenmiş portlar sessiz kalır."

    if expired_cert_detected:
        stats["note"] += "  [!] Dikkat: Hedefte süresi dolmuş SSL sertifikası (2024-05-01) tespit edildi!"

    return "\n".join(out_lines), tcpdump, stats


# ==============================================================================
# ANA MASAÜSTÜ UYGULAMASI (TKINTER)
# ==============================================================================
class SiberLabApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SiberLab Masaüstü — TLS & MITM Simülatörü + Kali Nmap Laboratuvarı")
        self.geometry("1260x780")
        self.minsize(980, 640)
        self.configure(bg=BG_DARK)

        self._setup_styles()
        self._build_header()

        self.notebook = ttk.Notebook(self, style="Dark.TNotebook")
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.tls_frame = tk.Frame(self.notebook, bg=BG_DARK)
        self.nmap_frame = tk.Frame(self.notebook, bg=BG_DARK)

        self.notebook.add(self.tls_frame, text="  🔒 TLS Sertifika & MITM Simülatörü  ")
        self.notebook.add(self.nmap_frame, text="  💻 Kali Linux Nmap & tcpdump Laboratuvarı  ")
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        self._build_tls_tab()
        self._build_nmap_tab()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_close(self):
        self._stop_autoplay()
        if self.anim_job is not None:
            self.after_cancel(self.anim_job)
            self.anim_job = None
        self.destroy()

    def _on_tab_changed(self, event):
        if self.notebook.index(self.notebook.select()) == 1:
            self.cmd_entry.focus_set()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.TNotebook", background=BG_DARK, borderwidth=0)
        style.configure(
            "Dark.TNotebook.Tab",
            background=BG_PANEL,
            foreground=TEXT_MUTED,
            padding=(14, 8),
            font=FONT_UI_BOLD,
            borderwidth=0,
        )
        style.map(
            "Dark.TNotebook.Tab",
            background=[("selected", BG_CARD)],
            foreground=[("selected", ACCENT_BLUE)],
        )

    def _build_header(self):
        hdr = tk.Frame(self, bg=BG_PANEL, height=48, highlightbackground=BORDER, highlightthickness=1)
        hdr.pack(fill=tk.X, padx=10, pady=8)
        hdr.pack_propagate(False)

        tk.Label(
            hdr,
            text="⚡ SİBERLAB MASAÜSTÜ",
            bg=BG_PANEL,
            fg=ACCENT_CYAN,
            font=(_MONO_FAMILY, 13, "bold"),
        ).pack(side=tk.LEFT, padx=14)

        tk.Label(
            hdr,
            text="TLS El Sıkışma & MITM Akış Simülatörü  |  Kali Linux Nmap 7.95 + tcpdump Pratik Ortamı",
            bg=BG_PANEL,
            fg=TEXT_MUTED,
            font=FONT_UI,
        ).pack(side=tk.LEFT, padx=6)

        tk.Label(
            hdr,
            text="Çevrimdışı Masaüstü v1.1",
            bg=BG_CARD,
            fg=ACCENT_GREEN,
            font=FONT_MONO_SM,
            padx=8,
            pady=3,
        ).pack(side=tk.RIGHT, padx=14)

    # ==========================================================================
    # MODÜL 1: TLS SERTİFİKA & MITM SİMÜLATÖRÜ UI
    # ==========================================================================
    def _build_tls_tab(self):
        self.current_scenario_key = "valid"
        self.current_step_idx = 0
        self.auto_play_job = None
        self.anim_job = None
        self.anim_progress = 0.0
        self.node_bboxes = []
        self.active_edge_coords = None

        top_bar = tk.Frame(self.tls_frame, bg=BG_DARK)
        top_bar.pack(fill=tk.X, padx=8, pady=(10, 6))

        self.scen_buttons = {}
        for key, scen in TLS_SCENARIOS.items():
            btn = tk.Button(
                top_bar,
                text=scen["tab_title"],
                font=FONT_UI_BOLD,
                bg=BG_PANEL,
                fg=TEXT_MAIN,
                activebackground=BG_CARD,
                activeforeground=ACCENT_BLUE,
                relief=tk.FLAT,
                bd=0,
                padx=14,
                pady=8,
                cursor="hand2",
                command=lambda k=key: self._select_tls_scenario(k),
            )
            btn.pack(side=tk.LEFT, padx=(0, 8))
            self.scen_buttons[key] = btn

        ctrl_frame = tk.Frame(top_bar, bg=BG_DARK)
        ctrl_frame.pack(side=tk.RIGHT)

        self.btn_prev = tk.Button(
            ctrl_frame, text="◄ Önceki Adım", font=FONT_UI_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, relief=tk.FLAT, padx=10, pady=6,
            cursor="hand2", command=self._tls_prev_step
        )
        self.btn_prev.pack(side=tk.LEFT, padx=4)

        self.btn_next = tk.Button(
            ctrl_frame, text="Sonraki Adım ►", font=FONT_UI_BOLD,
            bg=ACCENT_BLUE, fg="#0a0e14", relief=tk.FLAT, padx=12, pady=6,
            cursor="hand2", command=self._tls_next_step
        )
        self.btn_next.pack(side=tk.LEFT, padx=4)

        self.btn_play = tk.Button(
            ctrl_frame, text="▶ Otomatik Oynat", font=FONT_UI_BOLD,
            bg=BG_CARD, fg=ACCENT_GREEN, relief=tk.FLAT, padx=10, pady=6,
            cursor="hand2", command=self._tls_toggle_autoplay
        )
        self.btn_play.pack(side=tk.LEFT, padx=4)

        self.tls_subtitle_lbl = tk.Label(
            self.tls_frame, text="", bg=BG_DARK, fg=TEXT_MUTED, font=FONT_UI, anchor="w"
        )
        self.tls_subtitle_lbl.pack(fill=tk.X, padx=10, pady=(0, 6))

        canvas_wrap = tk.Frame(self.tls_frame, bg=BG_TERM, highlightbackground=BORDER, highlightthickness=1)
        canvas_wrap.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        self.tls_canvas = tk.Canvas(canvas_wrap, bg=BG_TERM, highlightthickness=0, height=270)
        self.tls_canvas.pack(fill=tk.BOTH, expand=True)
        self.tls_canvas.bind("<Configure>", lambda e: self._draw_tls_diagram())
        self.tls_canvas.bind("<Button-1>", self._on_tls_canvas_click)

        detail_card = tk.Frame(self.tls_frame, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        detail_card.pack(fill=tk.X, padx=8, pady=6)

        hdr_row = tk.Frame(detail_card, bg=BG_PANEL)
        hdr_row.pack(fill=tk.X, padx=14, pady=(10, 4))

        self.step_badge_lbl = tk.Label(
            hdr_row, text="ADIM 1/5", bg=ACCENT_BLUE, fg="#0a0e14",
            font=FONT_MONO_SM_BOLD, padx=8, pady=2
        )
        self.step_badge_lbl.pack(side=tk.LEFT)

        self.step_title_lbl = tk.Label(
            hdr_row, text="", bg=BG_PANEL, fg=TEXT_MAIN, font=FONT_TITLE
        )
        self.step_title_lbl.pack(side=tk.LEFT, padx=10)

        self.step_role_lbl = tk.Label(
            hdr_row, text="", bg=BG_PANEL, fg=TEXT_MUTED, font=FONT_MONO_SM
        )
        self.step_role_lbl.pack(side=tk.RIGHT)

        self.step_packet_lbl = tk.Label(
            detail_card, text="", bg=BG_TERM, fg=ACCENT_CYAN,
            font=FONT_MONO, anchor="w", padx=10, pady=6
        )
        self.step_packet_lbl.pack(fill=tk.X, padx=14, pady=4)

        self.step_desc_lbl = tk.Label(
            detail_card, text="", bg=BG_PANEL, fg=TEXT_MAIN,
            font=FONT_UI, anchor="w", justify=tk.LEFT, wraplength=900
        )
        self.step_desc_lbl.pack(fill=tk.X, padx=14, pady=(4, 12))
        detail_card.bind(
            "<Configure>",
            lambda e: self.step_desc_lbl.configure(wraplength=max(300, e.width - 36))
        )

        summary_bar = tk.Frame(self.tls_frame, bg=BG_DARK)
        summary_bar.pack(fill=tk.X, padx=8, pady=(2, 8))

        self.sum_cards = {}
        for idx, (k, title) in enumerate([
            ("encryption", "ŞİFRELEME DURUMU"),
            ("identity", "KİMLİK DOĞRULAMA"),
            ("risk", "SALDIRI RİSKİ"),
        ]):
            c = tk.Frame(summary_bar, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
            c.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0 if idx == 0 else 6, 0))
            tk.Label(c, text=title, bg=BG_PANEL, fg=TEXT_MUTED, font=FONT_MONO_SM_BOLD).pack(anchor="w", padx=12, pady=(8, 2))
            val_lbl = tk.Label(c, text="-", bg=BG_PANEL, fg=ACCENT_GREEN, font=(_UI_FAMILY, 11, "bold"))
            val_lbl.pack(anchor="w", padx=12, pady=(0, 8))
            self.sum_cards[k] = val_lbl

        self._select_tls_scenario("valid")
        self._animate_tls_packet()

    def _select_tls_scenario(self, key):
        self._stop_autoplay()
        self.current_scenario_key = key
        self.current_step_idx = 0

        for k, btn in self.scen_buttons.items():
            if k == key:
                color = ACCENT_GREEN if k == "valid" else (ACCENT_AMBER if k == "expired" else ACCENT_RED)
                btn.configure(bg=color, fg="#0a0e14")
            else:
                btn.configure(bg=BG_PANEL, fg=TEXT_MAIN)

        scen = TLS_SCENARIOS[key]
        self.tls_subtitle_lbl.configure(
            text=f"Senaryo Özeti: {scen['subtitle']}  (Herhangi bir düğüme tıklayarak detayını görebilirsiniz)"
        )

        for sk, (text, color) in scen["summary"].items():
            self.sum_cards[sk].configure(text=text, fg=color)

        self._update_tls_step_view()

    def _tls_prev_step(self):
        self._stop_autoplay()
        if self.current_step_idx > 0:
            self.current_step_idx -= 1
            self._update_tls_step_view()

    def _tls_next_step(self):
        scen = TLS_SCENARIOS[self.current_scenario_key]
        if self.current_step_idx < len(scen["nodes"]) - 1:
            self.current_step_idx += 1
        else:
            self.current_step_idx = 0
        self._update_tls_step_view()

    def _tls_toggle_autoplay(self):
        if self.auto_play_job is not None:
            self._stop_autoplay()
        else:
            self.btn_play.configure(text="⏸ Durdur", fg=ACCENT_AMBER)
            self._autoplay_tick()

    def _stop_autoplay(self):
        if self.auto_play_job is not None:
            self.after_cancel(self.auto_play_job)
            self.auto_play_job = None
        if hasattr(self, "btn_play"):
            self.btn_play.configure(text="▶ Otomatik Oynat", fg=ACCENT_GREEN)

    def _autoplay_tick(self):
        scen = TLS_SCENARIOS[self.current_scenario_key]
        if self.current_step_idx < len(scen["nodes"]) - 1:
            self.current_step_idx += 1
            self._update_tls_step_view()
            self.auto_play_job = self.after(2200, self._autoplay_tick)
        else:
            self._stop_autoplay()

    def _update_tls_step_view(self):
        scen = TLS_SCENARIOS[self.current_scenario_key]
        nodes = scen["nodes"]
        node = nodes[self.current_step_idx]

        status_color = {"ok": ACCENT_GREEN, "warn": ACCENT_AMBER, "fail": ACCENT_RED}.get(
            node["status"], ACCENT_BLUE
        )
        self.step_badge_lbl.configure(
            text=f"ADIM {self.current_step_idx + 1} / {len(nodes)}",
            bg=status_color,
        )
        self.step_title_lbl.configure(text=f"{node['title']} — {node['short']}")
        self.step_role_lbl.configure(text=f"Bileşen: {node['role']}")
        self.step_packet_lbl.configure(text=f"▸ Paket / Kontrol:  {node['packet']}")
        self.step_desc_lbl.configure(text=node["desc"])
        self._draw_tls_diagram()

    def _draw_tls_diagram(self):
        c = self.tls_canvas
        c.delete("all")
        w = max(c.winfo_width(), 900)
        h = max(c.winfo_height(), 240)

        scen = TLS_SCENARIOS[self.current_scenario_key]
        nodes = scen["nodes"]
        n = len(nodes)

        margin_x = 45
        avail_w = w - 2 * margin_x
        gap = 38
        box_w = min(175, max(110, int((avail_w - gap * (n - 1)) / n)))
        box_h = 104
        total_w = n * box_w + (n - 1) * gap
        start_x = (w - total_w) // 2
        cy = h // 2

        self.node_bboxes = []
        centers = []

        for gx in range(0, w, 40):
            c.create_line(gx, 0, gx, h, fill="#11161d")
        for gy in range(0, h, 40):
            c.create_line(0, gy, w, gy, fill="#11161d")

        for i in range(n):
            x1 = start_x + i * (box_w + gap)
            y1 = cy - box_h // 2
            x2 = x1 + box_w
            y2 = cy + box_h // 2
            self.node_bboxes.append((x1, y1, x2, y2, i))
            centers.append(((x1 + x2) // 2, cy, x1, x2))

        for i in range(n - 1):
            _, _, _, r_x = centers[i]
            _, _, l_x, _ = centers[i + 1]
            is_passed = i < self.current_step_idx
            is_active_edge = i == self.current_step_idx
            edge_color = ACCENT_BLUE if is_active_edge else (ACCENT_GREEN if is_passed else BORDER)
            if is_passed and nodes[i + 1]["status"] == "fail":
                edge_color = ACCENT_RED
            elif is_passed and nodes[i + 1]["status"] == "warn":
                edge_color = ACCENT_AMBER

            c.create_line(
                r_x, cy, l_x - 2, cy,
                fill=edge_color, width=3 if (is_active_edge or is_passed) else 2,
                arrow=tk.LAST, arrowshape=(10, 12, 5)
            )
            lbl = nodes[i]["edge_label"]
            if lbl:
                c.create_text(
                    (r_x + l_x) // 2, cy - 18,
                    text=lbl, fill=TEXT_MUTED if not is_active_edge else ACCENT_CYAN,
                    font=FONT_MONO_XS, width=gap + 44, justify=tk.CENTER
                )

        for i, node in enumerate(nodes):
            x1, y1, x2, y2, _ = self.node_bboxes[i]
            is_active = i == self.current_step_idx
            is_passed = i < self.current_step_idx

            col_map = {"ok": ACCENT_GREEN, "warn": ACCENT_AMBER, "fail": ACCENT_RED}
            st_col = col_map.get(node["status"], ACCENT_BLUE)

            outline_col = st_col if (is_active or is_passed) else BORDER
            fill_col = BG_CARD if is_active else BG_PANEL
            line_w = 3 if is_active else 1.5

            if is_active:
                c.create_rectangle(
                    x1 - 5, y1 - 5, x2 + 5, y2 + 5,
                    outline=st_col, width=1, dash=(4, 3)
                )

            c.create_rectangle(x1, y1, x2, y2, fill=fill_col, outline=outline_col, width=line_w)
            c.create_rectangle(x1, y1, x2, y1 + 6, fill=st_col if (is_active or is_passed) else BORDER, outline="")

            c.create_text(
                (x1 + x2) // 2, y1 + 22,
                text=f"ADIM {node['id']}", fill=st_col if (is_active or is_passed) else TEXT_MUTED,
                font=FONT_MONO_XS_BOLD
            )
            c.create_text(
                (x1 + x2) // 2, y1 + 48,
                text=node["title"], fill=TEXT_MAIN,
                font=(_UI_FAMILY, 9, "bold"), width=box_w - 14, justify=tk.CENTER
            )
            c.create_text(
                (x1 + x2) // 2, y1 + 80,
                text=node["short"], fill=st_col if is_active else TEXT_MUTED,
                font=FONT_MONO_XS, width=box_w - 14, justify=tk.CENTER
            )

        # Yalnızca paket noktasını çiz; animasyon sırasında tüm tuval yerine sadece bu nesne taşınacak
        if self.current_step_idx < n - 1:
            _, _, _, r_x = centers[self.current_step_idx]
            _, _, l_x, _ = centers[self.current_step_idx + 1]
            self.active_edge_coords = (r_x, l_x, cy)
            px = r_x + (l_x - r_x) * self.anim_progress
            c.create_oval(px - 5, cy - 5, px + 5, cy + 5, fill=ACCENT_CYAN, outline="#ffffff", width=1, tags="pkt_dot")
        else:
            self.active_edge_coords = None

    def _animate_tls_packet(self):
        self.anim_progress = (self.anim_progress + 0.06) % 1.0
        if self.notebook.index(self.notebook.select()) == 0 and self.active_edge_coords:
            r_x, l_x, cy = self.active_edge_coords
            px = r_x + (l_x - r_x) * self.anim_progress
            self.tls_canvas.coords("pkt_dot", px - 5, cy - 5, px + 5, cy + 5)
        self.anim_job = self.after(60, self._animate_tls_packet)

    def _on_tls_canvas_click(self, event):
        self._stop_autoplay()
        for x1, y1, x2, y2, idx in self.node_bboxes:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self.current_step_idx = idx
                self._update_tls_step_view()
                break

    # ==========================================================================
    # MODÜL 2: KALİ LİNUX NMAP + TCPDUMP TERMİNALİ UI
    # ==========================================================================
    def _build_nmap_tab(self):
        self.cmd_history = []
        self.hist_index = -1

        qbar = tk.Frame(self.nmap_frame, bg=BG_DARK)
        qbar.pack(fill=tk.X, padx=8, pady=(8, 4))

        tk.Label(qbar, text="Hızlı Komutlar:", bg=BG_DARK, fg=TEXT_MUTED, font=FONT_MONO_SM).pack(side=tk.LEFT, padx=(2, 6))
        quick_cmds = [
            ("Hedef Listesi", "cat targets.txt"),
            ("Web + SSL (-sC -sV)", "nmap -sC -sV 192.168.1.10"),
            ("Süresi Dolmuş SSL", "nmap -sC -sV 192.168.1.40"),
            ("Firewall Bypass (-Pn)", "nmap -Pn -sS -sV 192.168.1.30"),
            ("DC Agresif (-A)", "nmap -A 192.168.1.20"),
            ("Ağ Keşfi (-sn)", "nmap -sn 192.168.1.0/24"),
        ]
        for lbl, cmd in quick_cmds:
            tk.Button(
                qbar, text=lbl, font=FONT_MONO_SM, bg=BG_PANEL, fg=ACCENT_CYAN,
                activebackground=BG_CARD, activeforeground="#ffffff",
                relief=tk.FLAT, padx=8, pady=3, cursor="hand2",
                command=lambda c=cmd: self._run_quick_cmd(c)
            ).pack(side=tk.LEFT, padx=3)

        paned = tk.PanedWindow(self.nmap_frame, orient=tk.HORIZONTAL, bg=BORDER, sashwidth=4, sashrelief=tk.FLAT)
        paned.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        # SOL BÖLME: Kali Bash Terminali
        left_pane = tk.Frame(paned, bg=BG_TERM)
        paned.add(left_pane, width=720, minsize=420)

        self.term_output = tk.Text(
            left_pane, bg=BG_TERM, fg=TEXT_MAIN, font=FONT_MONO,
            insertbackground=ACCENT_GREEN, relief=tk.FLAT, wrap=tk.WORD,
            padx=10, pady=8, state=tk.DISABLED
        )
        term_scroll = tk.Scrollbar(left_pane, command=self.term_output.yview)
        self.term_output.configure(yscrollcommand=term_scroll.set)
        term_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.term_output.pack(fill=tk.BOTH, expand=True)

        self.term_output.tag_configure("prompt", foreground=ACCENT_RED, font=FONT_MONO_BOLD)
        self.term_output.tag_configure("cmd", foreground="#ffffff", font=FONT_MONO_BOLD)
        self.term_output.tag_configure("open", foreground=ACCENT_GREEN)
        self.term_output.tag_configure("warn", foreground=ACCENT_AMBER)
        self.term_output.tag_configure("err", foreground=ACCENT_RED)
        self.term_output.tag_configure("info", foreground=ACCENT_CYAN)
        self.term_output.tag_configure("muted", foreground=TEXT_MUTED)

        input_bar = tk.Frame(left_pane, bg="#11161f", pady=6, padx=8)
        input_bar.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Label(input_bar, text="root@kali:~#", bg="#11161f", fg=ACCENT_RED, font=FONT_MONO_BOLD).pack(side=tk.LEFT)

        self.cmd_entry = tk.Entry(
            input_bar, bg="#11161f", fg="#ffffff", insertbackground=ACCENT_GREEN,
            font=FONT_MONO, relief=tk.FLAT, bd=0
        )
        self.cmd_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
        self.cmd_entry.bind("<Return>", self._on_cmd_enter)
        self.cmd_entry.bind("<Up>", self._on_hist_up)
        self.cmd_entry.bind("<Down>", self._on_hist_down)
        self.cmd_entry.bind("<Tab>", self._on_tab_complete)
        self.cmd_entry.bind("<Control-l>", lambda e: (self._clear_terminal(), "break")[1])

        # SAĞ BÖLME: tcpdump + Paket Özeti
        right_pane = tk.Frame(paned, bg=BG_TERM)
        paned.add(right_pane, width=480, minsize=340)

        td_hdr = tk.Frame(right_pane, bg="#11161f")
        td_hdr.pack(fill=tk.X)
        tk.Label(
            td_hdr, text=" root@kali:~# tcpdump -i eth0 -n",
            bg="#11161f", fg=ACCENT_GREEN, font=FONT_MONO_SM_BOLD, anchor="w", pady=4
        ).pack(side=tk.LEFT)
        tk.Button(
            td_hdr, text="Temizle", font=FONT_MONO_XS, bg=BG_PANEL, fg=TEXT_MUTED,
            relief=tk.FLAT, padx=6, pady=1, cursor="hand2", command=self._clear_tcpdump
        ).pack(side=tk.RIGHT, padx=6, pady=2)

        td_wrap = tk.Frame(right_pane, bg=BG_TERM)
        td_wrap.pack(fill=tk.BOTH, expand=True)

        self.tcpdump_output = tk.Text(
            td_wrap, bg=BG_TERM, fg="#a5d6ff", font=FONT_MONO_SM,
            relief=tk.FLAT, wrap=tk.NONE, padx=8, pady=6, state=tk.DISABLED
        )
        td_vscroll = tk.Scrollbar(td_wrap, orient=tk.VERTICAL, command=self.tcpdump_output.yview)
        td_hscroll = tk.Scrollbar(td_wrap, orient=tk.HORIZONTAL, command=self.tcpdump_output.xview)
        self.tcpdump_output.configure(yscrollcommand=td_vscroll.set, xscrollcommand=td_hscroll.set)
        td_vscroll.pack(side=tk.RIGHT, fill=tk.Y)
        td_hscroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.tcpdump_output.pack(fill=tk.BOTH, expand=True)

        self.tcpdump_output.tag_configure("syn", foreground=ACCENT_BLUE)
        self.tcpdump_output.tag_configure("synack", foreground=ACCENT_GREEN)
        self.tcpdump_output.tag_configure("rst", foreground=ACCENT_AMBER)
        self.tcpdump_output.tag_configure("drop", foreground=ACCENT_RED)
        self.tcpdump_output.tag_configure("icmp", foreground=ACCENT_PURPLE)

        pkt_box = tk.Frame(right_pane, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        pkt_box.pack(fill=tk.X, side=tk.BOTTOM, padx=4, pady=4)

        tk.Label(
            pkt_box, text="PAKET ÖZETİ (SON TARAMA)", bg=BG_PANEL,
            fg=ACCENT_CYAN, font=FONT_MONO_SM_BOLD, anchor="w"
        ).pack(fill=tk.X, padx=10, pady=(6, 2))

        self.pkt_counts_lbl = tk.Label(
            pkt_box,
            text="SYN: 0 | SYN-ACK: 0 | ACK: 0 | RST: 0 | ICMP: 0 | UDP: 0 | DROP: 0",
            bg=BG_TERM, fg=TEXT_MAIN, font=FONT_MONO_SM, anchor="w", padx=8, pady=5
        )
        self.pkt_counts_lbl.pack(fill=tk.X, padx=8, pady=2)

        self.pkt_note_lbl = tk.Label(
            pkt_box,
            text="Bir Nmap veya ping komutu çalıştırdığınızda arka plandaki paket analizi burada özetlenir.",
            bg=BG_PANEL, fg=TEXT_MUTED, font=FONT_UI_SM, anchor="w",
            justify=tk.LEFT, wraplength=320
        )
        self.pkt_note_lbl.pack(fill=tk.X, padx=10, pady=(2, 8))
        pkt_box.bind(
            "<Configure>",
            lambda e: self.pkt_note_lbl.configure(wraplength=max(200, e.width - 28))
        )

        tmux_bar = tk.Frame(self.nmap_frame, bg="#1f6f3b", height=22)
        tmux_bar.pack(fill=tk.X, padx=8, pady=(0, 4))
        tmux_bar.pack_propagate(False)
        tk.Label(tmux_bar, text=" [0] 0:bash*  1:tcpdump- ", bg="#1f6f3b", fg="#0a0e14", font=FONT_MONO_SM_BOLD).pack(side=tk.LEFT)
        tk.Label(tmux_bar, text="eth0: 192.168.1.5/24 | kali-linux ", bg="#1f6f3b", fg="#0a0e14", font=FONT_MONO_SM).pack(side=tk.RIGHT)

        self._append_term(
            "Kali GNU/Linux Rolling (SiberLab Masaüstü v1.1)\n"
            "Başlamak için 'cat targets.txt', 'help' veya doğrudan bir nmap komutu yazın.\n"
            "İpucu: Tab tuşu IP/dosya/komut tamamlar, Yukarı/Aşağı oklar geçmişte gezer.\n\n",
            "info",
        )
        self._append_tcpdump("tcpdump: verbose output suppressed, listening on eth0, link-type EN10MB\n", "syn")

    def _append_term(self, text, tag=None):
        self.term_output.configure(state=tk.NORMAL)
        if tag:
            self.term_output.insert(tk.END, text, tag)
        else:
            for line in text.splitlines(True):
                if " open " in line or " open|" in line:
                    self.term_output.insert(tk.END, line, "open")
                elif "filtered" in line or "seems down" in line:
                    self.term_output.insert(tk.END, line, "warn")
                elif line.startswith("|"):
                    self.term_output.insert(tk.END, line, "info")
                else:
                    self.term_output.insert(tk.END, line)
        self.term_output.see(tk.END)
        self.term_output.configure(state=tk.DISABLED)

    def _append_tcpdump(self, text, tag=None):
        self.tcpdump_output.configure(state=tk.NORMAL)
        if tag:
            self.tcpdump_output.insert(tk.END, text, tag)
        else:
            for line in text.splitlines(True):
                if "[DROPPED" in line or "[NO REPLY" in line or "TIMEOUT" in line:
                    self.tcpdump_output.insert(tk.END, line, "drop")
                elif "Flags [S.]" in line:
                    self.tcpdump_output.insert(tk.END, line, "synack")
                elif "Flags [R" in line:
                    self.tcpdump_output.insert(tk.END, line, "rst")
                elif "ICMP" in line:
                    self.tcpdump_output.insert(tk.END, line, "icmp")
                else:
                    self.tcpdump_output.insert(tk.END, line, "syn")
        self.tcpdump_output.see(tk.END)
        self.tcpdump_output.configure(state=tk.DISABLED)

    def _clear_terminal(self):
        self.term_output.configure(state=tk.NORMAL)
        self.term_output.delete("1.0", tk.END)
        self.term_output.configure(state=tk.DISABLED)

    def _clear_tcpdump(self):
        self.tcpdump_output.configure(state=tk.NORMAL)
        self.tcpdump_output.delete("1.0", tk.END)
        self.tcpdump_output.configure(state=tk.DISABLED)
        self._append_tcpdump("tcpdump: listening on eth0, link-type EN10MB\n", "syn")

    def _run_quick_cmd(self, cmd):
        self.cmd_entry.delete(0, tk.END)
        self._execute_shell_command(cmd)
        self.cmd_entry.focus_set()

    def _on_cmd_enter(self, event):
        cmd = self.cmd_entry.get().strip()
        self.cmd_entry.delete(0, tk.END)
        if not cmd:
            self._append_term("root@kali:~# \n", "prompt")
            return
        self._execute_shell_command(cmd)

    def _on_hist_up(self, event):
        if not self.cmd_history:
            return
        if self.hist_index < len(self.cmd_history) - 1:
            self.hist_index += 1
        self.cmd_entry.delete(0, tk.END)
        self.cmd_entry.insert(0, self.cmd_history[-(self.hist_index + 1)])

    def _on_hist_down(self, event):
        if self.hist_index > 0:
            self.hist_index -= 1
            self.cmd_entry.delete(0, tk.END)
            self.cmd_entry.insert(0, self.cmd_history[-(self.hist_index + 1)])
        else:
            self.hist_index = -1
            self.cmd_entry.delete(0, tk.END)

    def _on_tab_complete(self, event):
        text = self.cmd_entry.get()
        parts = text.split(" ")
        last = parts[-1]
        if len(parts) == 1:
            candidates = ["nmap", "ping", "clear", "help", "ls", "cat", "ip", "ifconfig", "whoami", "uname", "history", "pwd", "exit"]
        else:
            candidates = [
                "targets.txt", "notes.txt", "/etc/hosts",
                "192.168.1.10", "192.168.1.20", "192.168.1.30", "192.168.1.40", "192.168.1.0/24",
                "web-prod.local", "dc01.corp.local", "fw-db.internal", "legacy-ftp.local",
            ]
        if last:
            for c in candidates:
                if c.startswith(last):
                    parts[-1] = c
                    self.cmd_entry.delete(0, tk.END)
                    self.cmd_entry.insert(0, " ".join(parts))
                    break
        return "break"

    def _handle_ping(self, parts):
        # Linux alışkanlığı: ping -c 4 192.168.1.10 veya ping web-prod.local desteği
        count = 3
        target_tok = None
        i = 1
        while i < len(parts):
            if parts[i] == "-c" and i + 1 < len(parts) and parts[i + 1].isdigit():
                count = max(1, min(10, int(parts[i + 1])))
                i += 2
                continue
            elif parts[i].startswith("-"):
                i += 1
                continue
            else:
                target_tok = parts[i]
                i += 1

        if not target_tok:
            self._append_term("Kullanım: ping [-c sayı] <IP veya hostname>\n\n", "err")
            return

        ip = resolve_host_token(target_tok) or target_tok
        self._append_term(f"PING {target_tok} ({ip}) 56(84) bytes of data.\n")
        if ip in TARGETS and TARGETS[ip]["icmp_allowed"]:
            ttl = TARGETS[ip]["ttl"]
            for seq in range(1, count + 1):
                ms = round(random.uniform(0.4, 1.9), 2)
                self._append_term(f"64 bytes from {ip}: icmp_seq={seq} ttl={ttl} time={ms} ms\n", "open")
                self._append_tcpdump(f"IP {ATTACKER_IP} > {ip}: ICMP echo request, seq {seq}\n", "icmp")
                self._append_tcpdump(f"IP {ip} > {ATTACKER_IP}: ICMP echo reply, seq {seq}\n", "synack")
            self._append_term(
                f"--- {target_tok} ping statistics ---\n{count} packets transmitted, {count} received, 0% packet loss\n\n"
            )
            self.pkt_counts_lbl.configure(
                text=f"SYN: 0 | SYN-ACK: 0 | ACK: 0 | RST: 0 | ICMP: {count * 2} | UDP: 0 | DROP: 0"
            )
            self.pkt_note_lbl.configure(text=f"{ip} ICMP Echo paketlerine yanıt verdi (TTL={ttl}).")
        else:
            for seq in range(1, count + 1):
                self._append_tcpdump(f"IP {ATTACKER_IP} > {ip}: ICMP echo request, seq {seq}\n", "icmp")
                self._append_tcpdump(f"IP {ip} > {ATTACKER_IP}: [DROPPED / NO REPLY]\n", "drop")
            self._append_term(
                f"--- {target_tok} ping statistics ---\n{count} packets transmitted, 0 received, 100% packet loss\n\n",
                "warn",
            )
            self.pkt_counts_lbl.configure(
                text=f"SYN: 0 | SYN-ACK: 0 | ACK: 0 | RST: 0 | ICMP: {count} | UDP: 0 | DROP: {count}"
            )
            self.pkt_note_lbl.configure(
                text=f"{ip} ping paketlerini düşürdü (DROP). Nmap ile taramak için -Pn kullanın!"
            )

    def _execute_shell_command(self, cmd):
        self.cmd_history.append(cmd)
        self.hist_index = -1
        self._append_term("root@kali:~# ", "prompt")
        self._append_term(cmd + "\n", "cmd")

        parts = cmd.split()
        base = parts[0]

        if base == "clear":
            self._clear_terminal()
        elif base == "exit":
            self._on_close()
        elif base == "pwd":
            self._append_term("/root\n\n")
        elif base == "help":
            self._append_term(
                "Kullanılabilir Komutlar:\n"
                "  nmap <bayraklar> <hedef>  : Nmap 7.95 taraması (-sS, -sT, -sU, -sA, -sV, -sC, -O, -A, -Pn, -p)\n"
                "  ping [-c N] <IP/host>     : Hedefe ICMP Echo gönderir\n"
                "  cat targets.txt           : Sanal lab hedeflerini ve senaryoları listeler\n"
                "  cat notes.txt             : Lab görev ipuçlarını gösterir\n"
                "  cat /etc/hosts            : Yerel alan adı eşleşmelerini gösterir\n"
                "  ls / ls -la / pwd         : Dizin ve dosya bilgisi\n"
                "  ip a / ifconfig           : Ağ arayüzü bilgisi (eth0: 192.168.1.5)\n"
                "  uname -a / whoami / history / clear / exit\n\n",
                "info",
            )
        elif base == "ls":
            if "-la" in parts or "-l" in parts:
                self._append_term(
                    "total 16\n"
                    "drwxr-xr-x 2 root root 4096 Nov 28 19:00 .\n"
                    "-rw-r--r-- 1 root root  348 Nov 28 19:00 targets.txt\n"
                    "-rw-r--r-- 1 root root  215 Nov 28 19:00 notes.txt\n\n"
                )
            else:
                self._append_term("targets.txt  notes.txt\n\n")
        elif base == "cat":
            raw_arg = parts[1] if len(parts) > 1 else ""
            arg = raw_arg[2:] if raw_arg.startswith("./") else raw_arg
            if arg == "targets.txt":
                lines = ["# Sanal Lab Hedef Ağı (192.168.1.0/24)"]
                for ip, d in TARGETS.items():
                    lines.append(f"{ip:<15} {d['hostname']:<18} -> {d['firewall']}")
                self._append_term("\n".join(lines) + "\n\n", "info")
            elif arg == "notes.txt":
                self._append_term(
                    "- 192.168.1.30 ping (ICMP) engelliyor -> -Pn ile tara!\n"
                    "- 192.168.1.40 üzerinde süresi dolmuş SSL sertifikası ve anonim FTP var.\n"
                    "- 192.168.1.10 web-prod.local sertifikasını -sC ile kontrol et.\n\n",
                    "warn",
                )
            elif arg == "/etc/hosts":
                lines = ["127.0.0.1       localhost", "192.168.1.5     kali"]
                for ip, d in TARGETS.items():
                    lines.append(f"{ip:<15} {d['hostname']}")
                self._append_term("\n".join(lines) + "\n\n")
            else:
                self._append_term(f"cat: {raw_arg}: No such file or directory\n\n", "err")
        elif base in ("ip", "ifconfig"):
            self._append_term(
                "2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500\n"
                "    link/ether 00:0c:29:aa:bb:cc brd ff:ff:ff:ff:ff:ff\n"
                "    inet 192.168.1.5/24 brd 192.168.1.255 scope global eth0\n\n"
            )
        elif base == "whoami":
            self._append_term("root\n\n")
        elif base == "uname":
            self._append_term("Linux kali 6.8.11-kali-amd64 #1 SMP PREEMPT_DYNAMIC x86_64 GNU/Linux\n\n")
        elif base == "history":
            for idx, h in enumerate(self.cmd_history, 1):
                self._append_term(f"  {idx:>3}  {h}\n")
            self._append_term("\n")
        elif base == "ping":
            self._handle_ping(parts)
        elif base == "nmap":
            out_txt, td_lines, stats = run_nmap_simulation(cmd)
            self._append_term(out_txt + "\n\n")
            if td_lines:
                self._append_tcpdump(f"\n--- [{cmd}] ---\n", "syn")
                self._append_tcpdump("\n".join(td_lines[:80]) + "\n")
                if len(td_lines) > 80:
                    self._append_tcpdump(f"... (+{len(td_lines) - 80} ek paket)\n", "syn")
            if stats:
                summary_str = (
                    f"SYN: {stats['SYN']} | SYN-ACK: {stats['SYN-ACK']} | ACK: {stats['ACK']} | "
                    f"RST: {stats['RST']} | ICMP: {stats['ICMP']} | UDP: {stats['UDP']} | DROP: {stats['DROP']}"
                )
                self.pkt_counts_lbl.configure(text=summary_str)
                self.pkt_note_lbl.configure(text=stats["note"])
        else:
            self._append_term(f"bash: {base}: command not found (Komutlar için 'help' yazın)\n\n", "err")


if __name__ == "__main__":
    app = SiberLabApp()
    app.mainloop()
