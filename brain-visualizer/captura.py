"""Saca la imagen de Cortex para Slack: abre la vista en modo captura y guarda un PNG."""
import sys
from playwright.sync_api import sync_playwright


def capturar(url: str, salida: str, ancho: int = 1600, alto: int = 1000) -> str:
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": ancho, "height": alto}, device_scale_factor=2)
        pg.goto(url.rstrip("/") + "/?captura=1", timeout=120_000)
        pg.wait_for_function("window.__listo === true", timeout=120_000)
        pg.wait_for_timeout(2500)
        pg.screenshot(path=salida)
        b.close()
    return salida


if __name__ == "__main__":
    print(capturar(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080", sys.argv[2] if len(sys.argv) > 2 else "cortex.png"))
