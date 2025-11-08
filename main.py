import concurrent.futures
import requests
import time
import json
import random

URLS_FILE = "data/urls.txt"
MAX_WORKERS = 5  
TIMEOUT = 5
RETRIES = 3

def leer_urls():
    with open(URLS_FILE, "r") as f:
        return [line.strip() for line in f if line.strip()]

def fetch(url):
    for intento in range(1, RETRIES + 1):
        try:
            r = requests.get(url, timeout=TIMEOUT)
            return {"url": url, "status": r.status_code, "ok": r.ok, "intentos": intento}
        except requests.RequestException as e:
            if intento < RETRIES:
                espera = 0.5 * (2 ** (intento - 1)) + random.uniform(0, 0.3)
                time.sleep(espera)
            else:
                return {"url": url, "status": None, "ok": False, "intentos": intento, "error": str(e)}

def main():
    urls = leer_urls()
    resultados = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futuros = [executor.submit(fetch, url) for url in urls]
        for futuro in concurrent.futures.as_completed(futuros):
            resultado = futuro.result()
            resultados.append(resultado)
            print(f"Completado: {resultado['url']} → {resultado.get('status')}")

    with open("resultados.json", "w", encoding="utf-8") as f:
        json.dump(resultados, f, indent=2, ensure_ascii=False)

    print("\nResumen:")
    print(json.dumps(resultados, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
