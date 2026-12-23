import json, re, subprocess, sys

CANAL = "UCSJ4gkVC6NrvII8umztf0Ow"
TITULO = ("lofi hip hop radio", "relax/study")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def baixar(url):
    r = subprocess.run(
        ["curl", "-sL", "--max-time", "30", "-A", UA,
         "-H", "Accept-Language: en-US,en;q=0.9",
         "-b", "CONSENT=YES+1; SOCS=CAI", url],
        capture_output=True, check=True)
    return r.stdout.decode("utf-8", "replace")


def achar_videos(no, saida):
    if isinstance(no, dict):
        if no.get("contentId") and no.get("contentType") == "LOCKUP_CONTENT_TYPE_VIDEO":
            saida.append(no)
        for v in no.values():
            achar_videos(v, saida)
    elif isinstance(no, list):
        for v in no:
            achar_videos(v, saida)


def titulo(v):
    try:
        return v["metadata"]["lockupMetadataViewModel"]["title"]["content"]
    except (KeyError, TypeError):
        return ""


def ao_vivo(v):
    # transmissoes ao vivo trazem o selo LIVE na imagem; videos antigos trazem a duracao
    return "LIVE" in json.dumps(v.get("contentImage", {})).upper()


def main():
    html = baixar(f"https://www.youtube.com/channel/{CANAL}/streams")
    m = re.search(r"var ytInitialData\s*=\s*(\{.*?\});</script>", html, re.S)
    print("html bytes:", len(html), "| ytInitialData:", bool(m), file=sys.stderr)
    if not m:
        return 1
    videos = []
    achar_videos(json.loads(m.group(1)), videos)
    candidatos = []
    for v in videos:
        t = titulo(v)
        live = ao_vivo(v)
        print(f"  {v['contentId']} live={live} {t[:60]}", file=sys.stderr)
        if live and all(p in t.lower() for p in TITULO):
            candidatos.append(v["contentId"])
    if not candidatos:
        return 1
    print(candidatos[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
