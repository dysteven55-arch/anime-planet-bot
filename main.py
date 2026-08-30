import os
import time
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

RSS_URL = "https://www.otakunews.com/rss/rss.xml"

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

INTERVALO = 300  # 5 minutos


def obtener_noticias():
    req = urllib.request.Request(
        RSS_URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(req, timeout=30) as respuesta:
        datos = respuesta.read()

    raiz = ET.fromstring(datos)

    noticias = []

    for item in raiz.findall(".//item"):
        titulo = item.findtext("title", "").strip()
        enlace = item.findtext("link", "").strip()

        if titulo and enlace:
            noticias.append((titulo, enlace))

    return noticias


def enviar_telegram(texto):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    datos = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": texto,
        "disable_web_page_preview": "false"
    }).encode()

    req = urllib.request.Request(
        url,
        data=datos,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )

    with urllib.request.urlopen(req, timeout=30) as respuesta:
        return respuesta.read()


def main():
    if not TOKEN:
        print("ERROR: falta TELEGRAM_BOT_TOKEN")
        return

    if not CHAT_ID:
        print("ERROR: falta TELEGRAM_CHAT_ID")
        return

    ultima_noticia = None

    print("Bot iniciado correctamente.")
    print("Fuente:", RSS_URL)

    while True:
        try:
            noticias = obtener_noticias()

            print("Noticias encontradas:", len(noticias))

            if noticias:
                titulo, enlace = noticias[0]

                if ultima_noticia is None:
                    ultima_noticia = enlace
                    print("Primera ejecución: no se publica la noticia anterior.")

                elif enlace != ultima_noticia:
                    mensaje = f"📰 NUEVA NOTICIA DE ANIME\n\n{titulo}\n\n🔗 {enlace}"

                    enviar_telegram(mensaje)

                    print("Publicado:", titulo)

                    ultima_noticia = enlace

        except Exception as e:
            print("ERROR:", e)

        time.sleep(INTERVALO)


if __name__ == "__main__":
    main()
  
