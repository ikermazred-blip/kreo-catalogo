from pathlib import Path
import json
import re

path = Path("index.html")
html = path.read_text(encoding="utf-8")

match = re.search(r'(<script id="data" type="application/json">)(.*?)(</script>)', html, re.S)
if not match:
    raise SystemExit("No se encontró el bloque JSON de productos.")

products = json.loads(match.group(2))
changed = 0
for product in products:
    name = product.get("nombre")
    if isinstance(name, str):
        cleaned = re.sub(r"\s*con\s+luz(?:\s+LED)?\b", "", name, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s{2,}", " ", cleaned).strip(" -–—")
        if cleaned != name:
            product["nombre"] = cleaned
            changed += 1

new_json = json.dumps(products, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = html[:match.start(2)] + new_json + html[match.end(2):]

css = """
<style id="kreo-image-lightbox-style">
.kreo-lightbox{position:fixed;inset:0;z-index:999999;background:rgba(0,0,0,.92);display:flex;align-items:center;justify-content:center;padding:24px;cursor:zoom-out}
.kreo-lightbox img{display:block;max-width:94vw;max-height:92vh;width:auto;height:auto;object-fit:contain;border-radius:10px;box-shadow:0 12px 50px rgba(0,0,0,.65)}
.photo img{cursor:zoom-in}
</style>
"""
js = """
<script id="kreo-image-lightbox-script">
document.addEventListener('click', function(event) {
  const image = event.target.closest('.photo img');
  if (!image) return;
  event.preventDefault();
  event.stopPropagation();
  const overlay = document.createElement('div');
  overlay.className = 'kreo-lightbox';
  const enlarged = document.createElement('img');
  enlarged.src = image.currentSrc || image.src;
  enlarged.alt = image.alt || 'Imagen ampliada';
  overlay.appendChild(enlarged);
  overlay.addEventListener('click', () => overlay.remove());
  document.body.appendChild(overlay);
});
document.addEventListener('keydown', function(event) {
  if (event.key === 'Escape') document.querySelector('.kreo-lightbox')?.remove();
});
</script>
"""
if 'id="kreo-image-lightbox-style"' not in html:
    html += "\n" + css
if 'id="kreo-image-lightbox-script"' not in html:
    html += "\n" + js

path.write_text(html, encoding="utf-8")
print(f"Nombres actualizados: {changed}; ampliación de imágenes instalada.")


# Informe temporal para identificar productos cuyo nombre se modificó al quitar "con luz".
report = []
for product in products:
    name = product.get("nombre", "")
    if product.get("categoria") == "Ediciones especiales" or not name:
        report.append({
            "id": product.get("id"),
            "nombre": name,
            "categoria": product.get("categoria"),
            "equipo": product.get("equipo"),
            "etiquetas": product.get("etiquetas"),
            "url": product.get("url"),
            "foto_inicio": (product.get("foto") or "")[:180]
        })
Path("revision_productos.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
