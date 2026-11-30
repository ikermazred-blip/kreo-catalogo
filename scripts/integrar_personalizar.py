from pathlib import Path
import base64
import json
import re

path = Path("index.html")
html = path.read_text(encoding="utf-8")

# Quitar la mención a iluminación del producto de marco.
html = html.replace("Marco de camiseta con luz LED", "Marco de camiseta")

data_match = re.search(
    r'(<script id="data" type="application/json">)(.*?)(</script>)',
    html,
    re.S,
)
if not data_match:
    raise SystemExit("No se encontró el bloque de datos del catálogo.")

products = json.loads(data_match.group(2))
products = [p for p in products if p.get("id") != "personalizar"]

# Eliminar "con luz" de todos los nombres de productos, sin tocar imágenes ni descripciones.
for product in products:
    name = product.get("nombre")
    if isinstance(name, str):
        cleaned = re.sub(r"\s*con\s+luz(?:\s+LED)?\b", "", name, flags=re.IGNORECASE)
        product["nombre"] = re.sub(r"\s{2,}", " ", cleaned).strip(" -–—")

svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600">
<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#29251f"/><stop offset="1" stop-color="#090909"/></linearGradient></defs>
<rect width="800" height="600" fill="url(#bg)"/>
<rect x="220" y="34" width="360" height="532" rx="10" fill="#050505" stroke="#b78b45" stroke-width="9"/>
<rect x="245" y="58" width="310" height="485" fill="#f2f0e9"/>
<text x="400" y="105" text-anchor="middle" font-family="Arial" font-size="28" font-weight="bold" fill="#171717">TU EQUIPO</text>
<path d="M340 155 L375 135 L425 135 L460 155 L500 190 L465 230 L445 210 L445 365 L355 365 L355 210 L335 230 L300 190 Z" fill="#171717" stroke="#bd995e" stroke-width="5"/>
<path d="M375 137 L400 165 L425 137" fill="none" stroke="#bd995e" stroke-width="8"/>
<text x="400" y="292" text-anchor="middle" font-family="Arial" font-size="64" font-weight="bold" fill="#d8b36b">10</text>
<text x="400" y="330" text-anchor="middle" font-family="Arial" font-size="22" fill="#fff">NOMBRE</text>
<path d="M285 410 H515" stroke="#c9a66c" stroke-width="2"/>
<text x="400" y="455" text-anchor="middle" font-family="Arial" font-size="23" fill="#222">TU NOMBRE</text>
<text x="400" y="500" text-anchor="middle" font-family="cursive" font-size="22" fill="#222">Firma</text>
<text x="400" y="580" text-anchor="middle" font-family="Arial" font-size="15" letter-spacing="5" fill="#d8b36b">KREO · PERSONALIZA</text>
</svg>"""
photo = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

products.insert(0, {
    "id": "personalizar",
    "nombre": "Personalizar tu cuadro",
    "categoria": "Personalización",
    "equipo": "Diseño a medida",
    "etiquetas": ["Personalizar", "Cuadro", "Diseño personalizado"],
    "precio": "",
    "foto": photo,
    "licencia": "No aplica",
    "derechos": "No aplica",
    "url": "personaliza.html",
    "pagina": None,
})
new_json = json.dumps(products, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = html[:data_match.start(2)] + new_json + html[data_match.end(2):]

old_categories = "const categories=['Clubes','Selecciones nacionales','Leyendas del fútbol','Estrellas actuales','Ediciones especiales','Por revisar'];"
new_categories = "const categories=['Personalización','Clubes','Selecciones nacionales','Leyendas del fútbol','Estrellas actuales','Ediciones especiales','Por revisar'];"
if old_categories in html:
    html = html.replace(old_categories, new_categories, 1)
elif new_categories not in html:
    raise SystemExit("No se encontró la lista de categorías ni su versión actualizada.")

old_card = "function card(p){let c=el('article','');c.className='card';let ph=el('div','Fotografía pendiente');ph.className='photo';if(p.foto){let im=document.createElement('img');im.src=p.foto;im.alt=p.nombre;im.loading='lazy';im.style.cursor='zoom-in';im.title='Pulsa para ampliar la imagen';im.addEventListener('click',()=>{let overlay=document.createElement('div');overlay.className='image-lightbox';let large=document.createElement('img');large.src=im.src;large.alt=im.alt;overlay.append(large);overlay.addEventListener('click',()=>overlay.remove());document.body.append(overlay)});ph.replaceChildren(im)}let info=el('div','');info.className='info';info.append(el('small',p.equipo||p.categoria),el('h3',p.nombre),el('small',p.licencia==='Verificada'&&p.derechos==='Verificados'?'Autorización registrada':'Pendiente de autorización'));c.append(ph,info);return c}"
new_card = "function card(p){let c=el('article','');c.className='card';let ph=el('div','Fotografía pendiente');ph.className='photo';if(p.foto){let im=document.createElement('img');im.src=p.foto;im.alt=p.nombre;im.loading='lazy';im.style.cursor='zoom-in';im.title='Pulsa para ampliar la imagen';im.addEventListener('click',()=>{let overlay=document.createElement('div');overlay.className='image-lightbox';let large=document.createElement('img');large.src=im.src;large.alt=im.alt;overlay.append(large);overlay.addEventListener('click',()=>overlay.remove());document.body.append(overlay)});ph.replaceChildren(im)}let info=el('div','');info.className='info';if(p.id==='personalizar'){info.append(el('small','DISEÑO A MEDIDA'),el('h3',p.nombre),el('p','Diseña tu cuadro vitrina: elige el estilo, los colores y añade nombre, dorsal y firma.'));let a=el('a','Crear mi diseño');a.href=p.url;a.className='personalizar-link';info.append(a)}else{info.append(el('small',p.equipo||p.categoria),el('h3',p.nombre),el('small',p.licencia==='Verificada'&&p.derechos==='Verificados'?'Autorización registrada':'Pendiente de autorización'))}c.append(ph,info);return c}"
if old_card in html:
    html = html.replace(old_card, new_card, 1)
elif new_card not in html:
    raise SystemExit("No se encontró la función que dibuja las tarjetas ni su versión actualizada.")

css_anchor = ".image-lightbox{position:fixed;inset:0;z-index:99999;background:rgba(0,0,0,.9);display:flex;align-items:center;justify-content:center;padding:24px;cursor:zoom-out}.image-lightbox img{max-width:94vw;max-height:92vh;object-fit:contain;border-radius:10px;box-shadow:0 12px 50px rgba(0,0,0,.65)}.card{background:#141414;border-color:#353535}.photo{background:#0b0b0b}"
css_replacement = css_anchor + ".personalizar-link{display:inline-block;margin-top:12px;padding:10px 14px;background:#e4e4e4;color:#101010!important;border-radius:8px;text-decoration:none;font-weight:700}.personalizar-link:hover{background:#d8b36b}"
if css_anchor in html:
    html = html.replace(css_anchor, css_replacement, 1)
elif css_replacement not in html:
    raise SystemExit("No se encontró el bloque CSS de las tarjetas ni su versión actualizada.")

path.write_text(html, encoding="utf-8")
print("Producto Personalizar integrado. Modelos:", len(products))

# Actualización del catálogo: el marco se anuncia sin iluminación incluida.
