# report_bot.py
import random
import sys
import time
from typing import Literal
from instagrapi import Client
from instagrapi.exceptions import ClientError, LoginRequired, UserNotFound

ReportReason = Literal[
    "spam",
    "violence",
    "hate_speech",
    "self_injury",
    "sale_illegal_goods",
    "nudity",
    "bullying",
]

REPORT_REASONS: tuple[ReportReason, ...] = (
    "spam",
    "violence",
    "hate_speech",
    "self_injury",
    "sale_illegal_goods",
    "nudity",
    "bullying",
)

# ── CONFIG RESOLVER ──────────────────────────────────────────────────────────
CONFIG = {
    "username":        "UNSET",         # IG hesap kullanıcı adın
    "password":        "UNSET",         # IG hesap şifren
    "session_file":    "session.json",  # önbelleğe alınan oturum dosyası yolu
    "target_username": "UNSET",         # şikayet edilecek hesap
    "report_reason":   "spam",          # bkz. REPORT_REASONS
    "report_count":    10,
    "delay_min":       8.0,
    "delay_max":       20.0,
}
# ─────────────────────────────────────────────────────────────────────────────

cl: Client | None = None


def banner():
    print("""
\033[95m
  ██████╗ ███████╗██████╗  ██████╗ ██████╗ ████████╗
  ██╔══██╗██╔════╝██╔══██╗██╔═══██╗██╔══██╗╚══██╔══╝
  ██████╔╝█████╗  ██████╔╝██║   ██║██████╔╝   ██║   
  ██╔══██╗██╔══╝  ██╔═══╝ ██║   ██║██╔══██╗   ██║   
  ██║  ██║███████╗██║     ╚██████╔╝██║  ██║   ██║   
  ╚═╝  ╚═╝╚══════╝╚═╝      ╚═════╝ ╚═╝  ╚═╝   ╚═╝   
\033[0m
  \033[90mIG Report Bot — github.com/you\033[0m
""")


def print_menu():
    logged = f"\033[92m{CONFIG['username']}\033[0m" if cl is not None else "\033[91moturum açılmadı\033[0m"
    target = (
        f"\033[93m@{CONFIG['target_username']}\033[0m"
        if CONFIG["target_username"] != "UNSET"
        else "\033[91mayarlanmadı\033[0m"
    )

    print(f"""
\033[96m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m
  hesap    : {logged}
  hedef    : {target}
  sebep    : \033[93m{CONFIG['report_reason']}\033[0m
  adet     : \033[93m{CONFIG['report_count']}\033[0m
  gecikme  : \033[93m{CONFIG['delay_min']}s – {CONFIG['delay_max']}s\033[0m
\033[96m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m
  \033[97m[1]\033[0m hesap bilgilerini ayarla
  \033[97m[2]\033[0m hedef kullanıcı adını ayarla
  \033[97m[3]\033[0m şikayet sebebini ayarla
  \033[97m[4]\033[0m şikayet sayısını ayarla
  \033[97m[5]\033[0m gecikme aralığını ayarla
  \033[97m[6]\033[0m giriş yap / oturumu yenile
  \033[97m[7]\033[0m \033[91mşikayet döngüsünü başlat\033[0m
  \033[97m[0]\033[0m çıkış
\033[96m━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\033[0m""")


# ── SESSION ──────────────────────────────────────────────────────────────────

def do_login():
    global cl
    if CONFIG["username"] == "UNSET" or CONFIG["password"] == "UNSET":
        print("[!] önce hesap bilgilerini gir (seçenek 1)")
        return
    c = Client()
    c.delay_range = [2, 5]
    try:
        c.load_settings(CONFIG["session_file"])
        c.login(CONFIG["username"], CONFIG["password"])
        c.dump_settings(CONFIG["session_file"])
        print("[+] oturum yüklendi ve yenilendi")
    except FileNotFoundError:
        print("[*] oturum dosyası bulunamadı — sıfırdan giriş yapılıyor")
        c.login(CONFIG["username"], CONFIG["password"])
        c.dump_settings(CONFIG["session_file"])
        print(f"[+] oturum kaydedildi → {CONFIG['session_file']}")
    cl = c


# ── REPORT ───────────────────────────────────────────────────────────────────

def resolve_target() -> str | None:
    if cl is None:
        return None
    try:
        uid = str(cl.user_id_from_username(CONFIG["target_username"]))
        print(f"[+] @{CONFIG['target_username']} çözümlendi → uid {uid}")
        return uid
    except UserNotFound:
        print(f"[!] @{CONFIG['target_username']} bulunamadı — kullanıcı adını kontrol et")
        return None


def report_loop(uid: str):
    if cl is None:
        return
    reason: ReportReason = CONFIG["report_reason"]  # type: ignore[assignment]
    count = CONFIG["report_count"]
    dmin = CONFIG["delay_min"]
    dmax = CONFIG["delay_max"]

    print(f"[*] {count} şikayet gönderiliyor — sebep: {reason}\n")

    for i in range(1, count + 1):
        try:
            ok = cl.user_report(uid, reason=reason)
            print(f"[+] şikayet {i}/{count} gönderildi (ok={ok})")
        except LoginRequired:
            print("[!] oturum süresi doldu — yeniden giriş yapılıyor")
            cl.login(CONFIG["username"], CONFIG["password"])
            cl.dump_settings(CONFIG["session_file"])
            ok = cl.user_report(uid, reason=reason)
            print(f"[+] şikayet {i}/{count} yeniden doğrulama sonrası gönderildi (ok={ok})")
        except ClientError as e:
            print(f"[!] şikayet {i}/{count} başarısız — {e}")

        if i < count:
            delay = random.uniform(dmin, dmax)
            print(f"    {delay:.1f}s bekleniyor")
            time.sleep(delay)

    print(f"\n[✓] tamamlandı — uid {uid} hedefine {count} şikayet gönderildi")


# ── MENU HANDLERS ─────────────────────────────────────────────────────────────

def menu_set_credentials():
    u = input("  kullanıcı adı: ").strip()
    p = input("  şifre: ").strip()
    if u:
        CONFIG["username"] = u
    if p:
        CONFIG["password"] = p
    print("[+] bilgiler güncellendi — oturumu yenilemek için tekrar giriş yap (seçenek 6)")


def menu_set_target():
    t = input("  hedef kullanıcı adı (@ olmadan): ").strip().lstrip("@")
    if t:
        CONFIG["target_username"] = t
        print(f"[+] hedef ayarlandı → @{t}")


def menu_set_reason():
    print(f"  seçenekler: {', '.join(REPORT_REASONS)}")
    r = input("  sebep: ").strip().lower()
    if r in REPORT_REASONS:
        CONFIG["report_reason"] = r
        print(f"[+] sebep ayarlandı → {r}")
    else:
        print("[!] bilinmeyen sebep, mevcut ayar korunuyor")


def menu_set_count():
    try:
        n = int(input("  şikayet sayısı: ").strip())
        if n > 0:
            CONFIG["report_count"] = n
            print(f"[+] sayı ayarlandı → {n}")
    except ValueError:
        print("[!] geçerli bir sayı gir")


def menu_set_delay():
    try:
        lo = float(input("  minimum gecikme (saniye): ").strip())
        hi = float(input("  maksimum gecikme (saniye): ").strip())
        if 0 < lo <= hi:
            CONFIG["delay_min"] = lo
            CONFIG["delay_max"] = hi
            print(f"[+] gecikme ayarlandı → {lo}s – {hi}s")
        else:
            print("[!] minimum değer 0'dan büyük ve maksimuma eşit veya küçük olmalı")
    except ValueError:
        print("[!] sayısal değer gir")


def menu_start():
    if cl is None:
        print("[!] önce giriş yap (seçenek 6)")
        return
    if CONFIG["target_username"] == "UNSET":
        print("[!] önce hedef belirle (seçenek 2)")
        return
    uid = resolve_target()
    if uid is None:
        return
    confirm = (
        input(f"  @{CONFIG['target_username']} hesabına {CONFIG['report_count']} şikayet gönderilsin mi? [y/N]: ")
        .strip()
        .lower()
    )
    if confirm == "y":
        report_loop(uid)
    else:
        print("[*] iptal edildi")


# ── MAIN LOOP ─────────────────────────────────────────────────────────────────

def main():
    banner()
    while True:
        print_menu()
        choice = input("\n  > ").strip()
        print()
        match choice:
            case "1":
                menu_set_credentials()
            case "2":
                menu_set_target()
            case "3":
                menu_set_reason()
            case "4":
                menu_set_count()
            case "5":
                menu_set_delay()
            case "6":
                do_login()
            case "7":
                menu_start()
            case "0":
                print("[*] görüşürüz")
                sys.exit(0)
            case _:
                print("[!] geçersiz seçenek")


if __name__ == "__main__":
    main()