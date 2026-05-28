import json
import os
import re
from pathlib import Path
from rich.console import Console

console = Console()

TOOLS_DIR = Path(__file__).parent
TARGET_DB_PATH = TOOLS_DIR / "sites.json"

def parse_manga_url(url: str, original_slug: str):
    url = url.strip().rstrip('/')
    
    # Protocol ve www temizleme
    clean_url = re.sub(r'^https?://(www\d*\.)?', '', url, flags=re.IGNORECASE)
    
    # Domain ve Path ayrımı
    parts = clean_url.split('/', 1)
    base_domain = parts[0]
    path_suffix = parts[1] if len(parts) > 1 else ""
    
    # Sitenin CDN numaralandırmasını temizle (w1.site.com -> site.com)
    if base_domain.startswith("w") and len(base_domain) > 3 and base_domain[1].isdigit() and "." in base_domain:
        base_domain = base_domain.split(".", 1)[1]

    # --- ROUTE VE PATTERN BULMA MOTORU ---
    # Varsayılan değerler (eğer sadece ana sayfa girilirse)
    test_path = f"/manga/{original_slug}-chapter-1"
    url_pattern = "{mirror}/manga/" + original_slug + "-chapter-{chapter}"
    
    if path_suffix:
        # Eğer kullanıcı direkt bölüm linki girdiyse (Örn: manga/horimiya-chapter-1)
        # Bölüm numarasını dinamikleştirmek için regex kullanıyoruz
        if "chapter-" in path_suffix:
            # chapter-1, chapter-01, chapter-1.5 vb. durumları yakalar
            pattern_path = re.sub(r'chapter-\d+(?:\.\d+)?', 'chapter-{chapter}', path_suffix)
            test_path = f"/{path_suffix}"
            url_pattern = "{mirror}/" + pattern_path
        elif "chapters/" in path_suffix or "read/" in path_suffix:
            # /chapters/1 veya /read/1 tarzı düz sayısal route'lar için
            pattern_path = re.sub(r'\d+$', '{chapter}', path_suffix)
            test_path = f"/{path_suffix}"
            url_pattern = "{mirror}/" + pattern_path

    # JSON yapısını oluşturma
    entry_data = {
        "name": original_slug.title().replace("-", " "),
        "type": "dynamic",
        "base_domain": base_domain,
        "test_path": test_path,
        "url_pattern": url_pattern
    }
    
    return entry_data

def main():
    console.rule("[bold magenta]YOMI MANUEL LINK ENJEKTÖRÜ[/]")
    
    # Mevcut veritabanını yükle veya oluştur
    existing_sites = {}
    if TARGET_DB_PATH.exists():
        try:
            with open(TARGET_DB_PATH, 'r', encoding='utf-8') as f:
                existing_sites = json.load(f)
        except Exception as e:
            console.print(f"[yellow]Uyarı:[/] Veritabanı okunamadı, yeni oluşturuluyor. {e}")

    while True:
        console.print("\n[bold cyan]➔ Manganın Orijinal Slug'ı (raw-names.json'daki gibi):[/]")
        original_slug = input("> ").strip().lower()
        if not original_slug:
            break
            
        console.print("[bold green]➔ Bulduğun Linki Yapıştır (Bölüm veya Ana Link olabilir):[/]")
        url = input("> ").strip()
        if not url:
            continue

        try:
            entry = parse_manga_url(url, original_slug)
            
            # Veritabanına kaydet
            existing_sites[original_slug] = entry
            
            with open(TARGET_DB_PATH, 'w', encoding='utf-8') as f:
                json.dump(existing_sites, f, indent=2, ensure_ascii=False)
                
            console.print(f"\n✅ [bold green]BAŞARIYLA EKLENDİ ({original_slug}):[/]")
            console.print(json.dumps(entry, indent=2))
            
        except Exception as e:
            console.print(f"[bold red]Hata oluştu:[/] {e}")
            
        console.print("\n[dim]Devam etmek için ENTER'a bas, çıkmak için Ctrl+C yap.[/]")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n👋 Çıkış yapıldı.")