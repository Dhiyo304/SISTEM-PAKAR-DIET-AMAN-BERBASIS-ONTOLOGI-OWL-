from flask import Flask, render_template_string
from owlready2 import *

app = Flask(__name__)

# --- 1. SETUP ONTOLOGI ---
onto = get_ontology("http://example.org/food.owl")

with onto:
    # === Definisi Kelas ===
    class Bahan(Thing): pass
    class Alergen(Bahan): pass
    class Kacang(Alergen): pass
    class ProdukSusu(Alergen): pass
    class Seafood(Alergen): pass
    class Gluten(Alergen): pass

    class Resep(Thing): pass
    class Sarapan(Resep): pass
    class MakanSiang(Resep): pass
    class MakanMalam(Resep): pass
    class Camilan(Resep): pass
    class Minuman(Resep): pass

    class mengandung_bahan(ObjectProperty):
        domain = [Resep]
        range  = [Bahan]

    # === Instansiasi Bahan ===
    kacang  = Kacang("KacangTanah")
    mete    = Kacang("KacangMete")
    susu    = ProdukSusu("SusuSapi")
    keju    = ProdukSusu("Keju")
    yogurt  = ProdukSusu("Yogurt")
    udang   = Seafood("Udang")
    ikan    = Seafood("IkanSalmon")
    cumi    = Seafood("Cumi")
    terigu  = Gluten("TepungTerigu")
    bayam   = Bahan("Bayam")
    wortel  = Bahan("Wortel")
    tomat   = Bahan("Tomat")
    ayam    = Bahan("AyamFillet")
    telur   = Bahan("Telur")
    beras   = Bahan("Beras")
    kentang = Bahan("Kentang")
    oat     = Bahan("Oat")
    pisang  = Bahan("Pisang")
    apel    = Bahan("Apel")
    jahe    = Bahan("Jahe")

    # === Instansiasi Resep ===
    s1 = Sarapan("OatmealPisang");      s1.mengandung_bahan = [oat, pisang]
    s2 = Sarapan("RotiKacang");          s2.mengandung_bahan = [terigu, kacang]
    s3 = Sarapan("TelurDadar");          s3.mengandung_bahan = [telur]
    s4 = Sarapan("YogurtBuah");          s4.mengandung_bahan = [yogurt, apel, pisang]

    m1 = MakanSiang("NasiAyamBakar");   m1.mengandung_bahan = [beras, ayam]
    m2 = MakanSiang("MiGorengUdang");   m2.mengandung_bahan = [terigu, udang]
    m3 = MakanSiang("SaladSayur");      m3.mengandung_bahan = [bayam, wortel, tomat]
    m4 = MakanSiang("NasiGorengTelur"); m4.mengandung_bahan = [beras, telur]

    n1 = MakanMalam("UdangBakar");      n1.mengandung_bahan = [udang]
    n2 = MakanMalam("IkanSalmonGrill"); n2.mengandung_bahan = [ikan]
    n3 = MakanMalam("SopAyamWortel");   n3.mengandung_bahan = [ayam, wortel]
    n4 = MakanMalam("CumiCabai");       n4.mengandung_bahan = [cumi]
    n5 = MakanMalam("KentangKeju");     n5.mengandung_bahan = [kentang, keju]

    c1 = Camilan("RotiKeju");            c1.mengandung_bahan = [terigu, keju]
    c2 = Camilan("BuahApelSegar");      c2.mengandung_bahan = [apel]
    c3 = Camilan("CookiesMete");        c3.mengandung_bahan = [mete, terigu, susu]
    c4 = Camilan("KentangGoreng");      c4.mengandung_bahan = [kentang]

    mn1 = Minuman("SusuCokelat");       mn1.mengandung_bahan = [susu]
    mn2 = Minuman("JusWortel");         mn2.mengandung_bahan = [wortel]
    mn3 = Minuman("JaheHangat");        mn3.mengandung_bahan = [jahe]
    mn4 = Minuman("SmootheePisang");    mn4.mengandung_bahan = [pisang, yogurt]

# --- 2. CONFIG DISPLAY ---
KATEGORI_INFO = {
    "Sarapan":    {"emoji": "🌅", "label": "Sarapan",     "color": "warning"},
    "MakanSiang": {"emoji": "☀️",  "label": "Makan Siang", "color": "success"},
    "MakanMalam": {"emoji": "🌙", "label": "Makan Malam", "color": "primary"},
    "Camilan":    {"emoji": "🍿", "label": "Camilan",     "color": "info"},
    "Minuman":    {"emoji": "🥤", "label": "Minuman",     "color": "secondary"},
}

KELAS_RESEP = {
    "Sarapan": Sarapan,
    "MakanSiang": MakanSiang,
    "MakanMalam": MakanMalam,
    "Camilan": Camilan,
    "Minuman": Minuman,
}

# --- 3. HTML TEMPLATE ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>SafeBite Recommender</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { 
            background-image: url('https://cdn.wallpapersafari.com/1/78/kt0qwH.jpg'); 
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            background-repeat: no-repeat;
            font-family: 'Inter', sans-serif;
            position: relative;
        }
        body::before {
            content: "";
            position: fixed;
            top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(255, 255, 255, 0.60); /* 0.60 berarti 60% transparansi putih */
            z-index: -1;
        }
        .hero-card { border-radius: 20px; border: none; background: rgba(255, 255, 255, 0.9); }
        .recipe-card {
            border-radius: 12px; border: none;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            transition: transform .2s ease;
            background: white;
        }
        .recipe-card:hover { transform: translateY(-5px); }
        .filter-btn { border-radius: 30px !important; font-weight: 600; padding: 8px 20px; }
        .section-title { font-size: 0.75rem; font-weight: 800; color: #6c757d; letter-spacing: 1.5px; text-transform: uppercase; }
        footer { margin-top: 50px; color: #495057; }
    </style>
</head>
<body>
<div class="container py-5">
    <div class="card hero-card shadow-sm p-4 text-center mb-5">
        <h1 class="text-success fw-bold">🌿 SafeBite Recommender</h1>
        <p class="text-muted">Sistem Pakar Diet Aman Berbasis Ontologi (OWL)</p>

        <p class="section-title mt-3 mb-2">Pilih Alergi Anda</p>
        <div class="d-flex justify-content-center flex-wrap gap-2 mb-4">
            <a href="/recipes/safe-for/Alergen"    class="btn btn-danger filter-btn">⚠️ Semua Alergen</a>
            <a href="/recipes/safe-for/Kacang"     class="btn btn-warning filter-btn text-white">🥜 Kacang</a>
            <a href="/recipes/safe-for/ProdukSusu" class="btn btn-info filter-btn text-white">🥛 Susu</a>
            <a href="/recipes/safe-for/Seafood"    class="btn btn-primary filter-btn">🦐 Seafood</a>
            <a href="/recipes/safe-for/Gluten"     class="btn btn-dark filter-btn">🌾 Gluten</a>
            <a href="/"                            class="btn btn-outline-secondary filter-btn">🔄 Reset</a>
        </div>

        <p class="section-title mb-2">Cari Berdasarkan Kategori</p>
        <div class="d-flex justify-content-center flex-wrap gap-2">
            <a href="/kategori/Sarapan"    class="btn btn-outline-warning filter-btn">🌅 Sarapan</a>
            <a href="/kategori/MakanSiang" class="btn btn-outline-success filter-btn">☀️ Makan Siang</a>
            <a href="/kategori/MakanMalam" class="btn btn-outline-primary filter-btn">🌙 Makan Malam</a>
            <a href="/kategori/Camilan"    class="btn btn-outline-info filter-btn">🍿 Camilan</a>
            <a href="/kategori/Minuman"    class="btn btn-outline-secondary filter-btn">🥤 Minuman</a>
        </div>
    </div>

    <div class="text-center mb-4">
        <h2 class="fw-light">{{ judul }} <span class="badge bg-success shadow-sm">{{ filter_name }}</span></h2>
        <p class="text-dark fw-bold">{{ total }} resep ditemukan</p>
    </div>

    {% if grouped %}
        {% for kat, info, items in grouped %}
        <h5 class="mt-4 mb-3 fw-bold text-dark">{{ info.emoji }} {{ info.label }}</h5>
        <div class="row">
            {% for r in items %}
            <div class="col-md-4 mb-4">
                <div class="card recipe-card p-4 h-100">
                    <div class="d-flex justify-content-between mb-2">
                        <span class="badge bg-{{ info.color }} opacity-75">{{ info.label }}</span>
                    </div>
                    <h5 class="text-success fw-bold">🍲 {{ r.nama }}</h5>
                    <p class="text-muted small mt-2 mb-0">Bahan Utama:</p>
                    <p class="fw-bold text-dark">{{ r.bahan | join(', ') }}</p>
                </div>
            </div>
            {% endfor %}
        </div>
        {% endfor %}
    {% elif recipes %}
        <div class="row">
            {% for r in recipes %}
            <div class="col-md-4 mb-4">
                <div class="card recipe-card p-4 h-100">
                    <span class="badge bg-{{ r.kat_color }} w-25 mb-2">{{ r.kat_label }}</span>
                    <h5 class="text-success fw-bold">🍲 {{ r.nama }}</h5>
                    <p class="text-muted small mt-2 mb-0">Bahan Utama:</p>
                    <p class="fw-bold text-dark">{{ r.bahan | join(', ') }}</p>
                </div>
            </div>
            {% endfor %}
        </div>
    {% else %}
        <div class="card p-5 text-center bg-white shadow-sm border-0 mt-5">
            <p class="text-muted fs-5 mb-0">Klik tombol filter di atas untuk memulai pencarian resep aman.</p>
        </div>
    {% endif %}

    <footer class="text-center mt-5 pt-4">
        <hr class="w-25 mx-auto mb-4">
        <p class="mb-1">© 2026 <strong>I KADEK DHIYO DEWANGGA</strong></p>
        <p class="small text-secondary">Aplikasi Rekomendasi Resep Cerdas Berbasis Ontologi OWL Dan Reasoning</p>
    </footer>
</div>
</body>
</html>
"""

# --- 4. LOGIC FUNCTIONS ---
def get_kategori_info(resep_instance):
    for kat_name, kelas in KELAS_RESEP.items():
        if isinstance(resep_instance, kelas):
            return kat_name, KATEGORI_INFO[kat_name]
    return "Lainnya", {"emoji": "🍽️", "label": "Lainnya", "color": "secondary"}

# --- 5. ROUTES ---
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, recipes=[], grouped=None, total=0, filter_name="Semua", judul="Tampilan")

@app.route('/recipes/safe-for/<string:type>')
def get_safe(type):
    target_class = onto[type] or onto[type.capitalize()]
    if not target_class:
        return f"Kategori {type} tidak ditemukan!", 404

    forbidden = set(target_class.instances())
    for sub in target_class.subclasses():
        forbidden.update(sub.instances())

    grouped_dict = {k: [] for k in KELAS_RESEP}
    for r in Resep.instances():
        if not any(b in forbidden for b in r.mengandung_bahan):
            kat_name, info = get_kategori_info(r)
            if kat_name in grouped_dict:
                grouped_dict[kat_name].append({
                    "nama": r.name,
                    "bahan": [b.name for b in r.mengandung_bahan],
                    "kat_label": info["label"],
                    "kat_color": info["color"],
                })

    grouped = [(kat, KATEGORI_INFO[kat], items) for kat, items in grouped_dict.items() if items]
    total = sum(len(items) for _, _, items in grouped)

    return render_template_string(HTML_TEMPLATE, recipes=[], grouped=grouped, total=total, filter_name=type, judul="Aman dari Alergi:")

@app.route('/kategori/<string:kat>')
def get_by_kategori(kat):
    kelas = KELAS_RESEP.get(kat)
    if not kelas:
        return f"Kategori {kat} tidak ada!", 404

    info = KATEGORI_INFO[kat]
    recipes = [{
        "nama": r.name,
        "bahan": [b.name for b in r.mengandung_bahan],
        "kat_label": info["label"],
        "kat_color": info["color"],
    } for r in kelas.instances()]

    return render_template_string(HTML_TEMPLATE, recipes=recipes, grouped=None, total=len(recipes), filter_name=kat, judul="Menampilkan Kategori:")

if __name__ == '__main__':
    app.run(debug=True)