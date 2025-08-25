from sentence_transformers import SentenceTransformer, util
from fuzzywuzzy import fuzz
import re

model = SentenceTransformer("sentence-transformers/paraphrase-MiniLM-L6-v2")
matched_products = []

def extract_brand_model(normalized):
    tokens = normalized.lower().split()
    brand = tokens[0] if tokens else ""

    # Ardışık tokenları birleştirerek model adayı listesi oluştur
    combined_tokens = []
    i = 0
    while i < len(tokens):
        # Tek token
        single = tokens[i]

        # İki tokeni birleştirip kontrol et
        double = tokens[i] + (tokens[i+1] if i+1 < len(tokens) else "")

        # Üç tokeni birleştirip kontrol et (gerektiğinde)
        triple = tokens[i] + (tokens[i+1] if i+1 < len(tokens) else "") + (tokens[i+2] if i+2 < len(tokens) else "")

        # Öncelikle triple deneyelim
        if re.match(r"^[a-z]+[0-9]+[a-z0-9]*$", triple):
            combined_tokens.append(triple)
            i += 3
            continue
        # Sonra double
        elif re.match(r"^[a-z]+[0-9]+[a-z0-9]*$", double):
            combined_tokens.append(double)
            i += 2
            continue
        # Sonra single
        elif re.match(r"^[a-z]+[0-9]+[a-z0-9]*$", single):
            combined_tokens.append(single)
            i += 1
            continue
        else:
            i += 1

    # Eğer model bulunamadıysa boş string
    model = combined_tokens[0] if combined_tokens else ""

    return brand, model


def cross_brand_model_match(norm1, norm2):
    brand1, model1 = extract_brand_model(norm1)
    brand2, model2 = extract_brand_model(norm2)

    # Normal durum
    if brand1 == brand2 and model1 == model2:
        return True

    # Çapraz durumlar
    if brand1 == model2 or model1 == brand2:
        return True

    return False



def keywords_match(norm1, norm2, keywords):
    matched_keywords = 0
    for kw in keywords:
        if kw in norm1 and kw in norm2:
            matched_keywords += 1
    return matched_keywords > 0


def get_keywords(normalize):
    if "anfi" in normalize or "mixer" in normalize:
        return ["trafo", "bluetooth", "eko", "reverb", "karaoke", "usb", "sd", "T"]
    elif "mikrofon" in normalize:
        return ["kablosuz", "telsiz", "wireless", "usb", "kablolu", "jaklı", "yaka", "kafa", "headset", "el", "lavalier" ]
    elif "macbook" in normalize or "tablet" in normalize or  "bilgisayar" in normalize or "telefon" in normalize:
        return ["8gb","16gb","32gb","64gb","128gb","256gb","512gb", "1tb"]
    elif "hoparlr" in normalize or "hoparlor" in normalize or "speaker" in normalize:
        return ["horn", "hoparlör", "speaker", "trafolu","watt", "w", "50w", "100w", "150w", "200w", "250w", "300w", "500w","v", "volt", "70v", "100v", "120v", "220v", "ohm", "4 ohm", "8 ohm", "16 ohm","dış mekan", "iç mekan", "outdoor", "indoor","tiz", "bass", "fullrange", "2 yollu", "2-way", "3 yollu", "3-way","trafolu", "transformer", "line", "100v line", "frekan", "frekans",]
    else:
        return ["yok"]

def calculate_match_score(norm1, norm2 , emb1, emb2):

    score = 0
    # Embedding
    if emb1 is None or emb2 is None:
        emb1 = model.encode(norm1, convert_to_tensor=True)
        emb2 = model.encode(norm2, convert_to_tensor=True)

    cosine_score = util.cos_sim(emb1, emb2).item()
    if cosine_score > 0.92:
        score += 100
    elif cosine_score > 0.87:
        score += 80
    elif cosine_score > 0.70:
        score += 60
    elif cosine_score > 0.60:
        score += 50
    else:
        return 0
    print(f"embedding score = {score}")

    # Fuzzy string
    fuzzy_score = fuzz.token_sort_ratio(norm1, norm2)
    if fuzzy_score > 90:
        score += 70
    elif fuzzy_score > 80:
        score += 60
    elif fuzzy_score > 70:
        score += 50
    elif fuzzy_score > 60:
        score += 20
    print(f"fuzzy score = {score}")

    # Marka / model puanı
    brand1, model1 = extract_brand_model(norm1)
    brand2, model2 = extract_brand_model(norm2)

    if brand1 == brand2:
        score += 40

    if model1 == model2:
        score += 40

    if cross_brand_model_match(norm1, norm2):
        score += 40

    print(f"brand score = {score}")

    # Anahtar kelime uyumu varsa bonus ver
    keywords = get_keywords(norm1)
    if keywords_match(norm1, norm2, keywords):
        score += 50
    else:
        score += 20
    print(f"keywords score = {score}")

    return score

def compare_and_confirm(name1, name2, emb1, emb2, emb_i, emb_j):
    score = calculate_match_score(emb1, emb2, emb_i, emb_j)
    print(f"\n💬 Eşleşme Adayı:")
    print(f"  1: {name1}")
    print(f"  2: {name2}")
    print(f"🔢 Skor: {score}\n")

    if score > 270:
        print(f"✅ Eşleşti (otomatik):  \n- {name1} \n- {name2}")
        matched_products.append((name1, name2))
        return True
    elif score >= 130:
        choice = input("✅ Bu ürünler eşleşsin mi? [1 = Evet, 0 = Hayır]: ")
        return choice.strip() == "1"
    else:
        print(f"❌ Skor çok düşük, eşleşme önerilmiyor.\n- {name1} \n- {name2}")
        return False


for products in matched_products:
    print(f"eşleşen ürünler = {products}")