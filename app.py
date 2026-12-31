import re
import random
import streamlit as st

st.set_page_config(page_title="Képmutatás-Index & Társadalmi Norma Mérő", page_icon="🎭", layout="wide")

# --- REJTŐ JENŐI STÍLUSÚ DIAGNÓZISOK ---
def get_verdict(score: float):
    if score < 15:
        return (
            "🟢 0–14 pont: Sztoikus Szent vagy Vanek úr",
            "Itt kérem nincs semmi látnivaló. Amit mondasz, azt teszed, sőt néha még többet is. "
            "Annyira egyenes vagy, hogy Piszkos Fred két lépés távolságot tartana tőled, nehogy átragadjon rá a becsület."
        )
    elif score < 35:
        return (
            "🟡 15–34 pont: Normál Társadalmi Norma (Kegyes Kenőanyag)",
            "Ez nem képmutatás, hanem a civilizáció túlélési eszköze. Olyan, mint amikor azt mondod a főnöknek, "
            "hogy 'milyen érdekes prezentáció volt', miközben a lelked a Szingapúri kikötőben süllyed el. Teljesen normális."
        )
    elif score < 65:
        return (
            "🟠 35–64 pont: Fülig Jimmy-féle Rugalmas Erkölcs",
            "Itt már rezeg a léc! Az elveid szilárdak, mint a szikla – egészen addig, amíg nem kell érte fizetni "
            "vagy lemondani a második adag pacalról. Másoknál szigorúan számonkéred, magadnak viszont felmentést adsz."
        )
    else:
        return (
            "🔴 65–100 pont: Piszkos Fred-szintű Kőkemény Képmutatás",
            "Gratulálok! Ez már a kettős mérce olimpiai bajnoki címe. Miközben a fedélzeten a mértékletességről "
            "szónokolsz, a kabinban már csapolod a kapitány rumoshordóját – és még te vagy felháborodva, ha valaki szimatol."
        )

# --- BEÉPÍTETT CHAT ELEMZŐ MOTOR (HEURISZTIKUS NLP + MATEK) ---
def analyze_chat_scenario(text: str) -> dict:
    t = text.lower()

    # 1. Ellentmondás / Kettős mérce jelzők (Stated vs Revealed)
    contrast_words = ["de ", "közben", "viszont", "mégis", "miközben", "ellenben", "ugyanakkor", "titokban", "fű alatt", "kivéve", "nekem"]
    preach_words = ["hirdetem", "papok", "predikál", "elítélem", "posztolom", "követelem", "oktat", "számonkér", "hangsúlyozom", "mindig mondom", "elvem", "fontosnak tartom", "küzdök"]
    hypocrisy_triggers = ["magánrepülő", "suv", "terepjáró", "offshore", "feketén", "számla nélkül", "diéta", "torta", "csoki", "környezetvédelem", "klíma", "zöld", "spórol", "luxus", "őszinte", "hazud", "hűség", "csal"]

    contrast_hits = sum(1 for w in contrast_words if w in t)
    preach_hits = sum(1 for w in preach_words if w in t)
    trigger_hits = sum(1 for w in hypocrisy_triggers if w in t)

    # Kinyilatkoztatott elv (S) és Tényleges cselekvés (A) becslése a szövegből
    stated_est = min(98, 55 + preach_hits * 14 + trigger_hits * 6)
    action_est = max(10, 65 - contrast_hits * 18 - trigger_hits * 8)

    if contrast_hits == 0 and preach_hits == 0:
        # Általános társadalmi udvariasság esete
        stated_est = 60
        action_est = 42

    gap = max(0, stated_est - action_est)
    moralizing = 1.0 + min(0.45, preach_hits * 0.15)
    visibility = 1.0 + min(0.35, (1 if any(x in t for x in ["poszt", "linkedin", "facebook", "insta", "mindenkinek", "nyilvános"]) else 0.15))

    raw_score = min(100.0, gap * moralizing * visibility)
    # Kis determinisztikus szórás a szöveg hossza alapján, hogy életszerű legyen
    final_score = round(min(100.0, max(5.0, raw_score)), 1)

    is_norm = final_score < 35.0
    kategoria = "🤝 Normál Társadalmi Norma / Kegyes Udvariasság" if is_norm else "🎭 Képmutatás-gyanús Kettős Mérce"

    return {
        "score": final_score,
        "kategoria": kategoria,
        "stated": stated_est,
        "action": action_est,
        "contrast_hits": contrast_hits,
        "preach_hits": preach_hits
    }

# --- FEJLÉC ---
st.title("🎭 Képmutatás-Index & Társadalmi Norma Kalkulátor")
st.caption("Viselkedésgazdaságtani elemző • Kinyilatkoztatott elvek vs. Valódi tettek • Rejtő Jenő-kompatibilis diagnózissal")

tab_calc, tab_chat = st.tabs(["📊 1. Képmutatás-Index Kalkulátor (Matematikai Modell)", "💬 2. Képmutatás-Detektor Chat (Szituáció Elemző)"])

# === 1. FÜL: MATEMATIKAI KALKULÁTOR ===
with tab_calc:
    st.subheader("Számold ki egy tetszőleges emberi megnyilvánulás Képmutatás-Indexét!")
    st.write("Állítsd be a csúszkákat (akár saját magadra, akár egy ismerősödre), és nézd meg, hol húzódik a határ a **társadalmi kenőanyag** és a **kettős mérce** között.")

    c1, c2 = st.columns(2)
    with c1:
        s_val = st.slider("📢 Kinyilatkoztatott Elv erőssége (S) – Mennyire hangosan hirdeti?", 0, 100, 85)
        a_val = st.slider("🏃 Tényleges Cselekvés (A) – Mennyire tartja be a gyakorlatban?", 0, 100, 30)
        cost_val = st.slider("💸 Áldozati Költség (C) – Mennyire fájna/drága lenne betartani?", 0, 100, 25,
                             help="Ha nagyon drága vagy fájdalmas betartani az elvet, a modell enyhítő körülményként kezeli (emberi gyarlóság).")

    with c2:
        judge_val = st.slider("⚖️ Kioktatási Faktor – Mennyire ítél el másokat ugyanezért?", 0, 100, 70)
        pub_val = st.slider("📸 Kirakat-effektus (Virtue Signaling) – Mennyire posztolja / fitogtatja?", 0, 100, 60)

        with st.expander("📐 A képlet mögötti komoly közgazdaságtan"):
            st.latex(r"\text{KI} = \min\Big(100,\; \max(0, S - A) \times M \times V \times C\Big)")
            st.markdown("""
            * **Morális rés ($S - A$):** A szavak és a tettek közötti távolság.
            * **Kioktatási szorzó ($M$):** $1.0 \\rightarrow 1.5$ (másokat büntet, magát felmenti).
            * **Kirakat-szorzó ($V$):** $1.0 \\rightarrow 1.4$ (nyilvános morális tőkekovácsolás).
            * **Költség-kedvezmény ($C$):** $1.0 \\rightarrow 0.7$ (magas áldozatnál csökken a képmutatás súlya).
            """)

    # Számítás
    gap = max(0, s_val - a_val)
    m_mult = 1.0 + 0.5 * (judge_val / 100.0)
    v_mult = 1.0 + 0.4 * (pub_val / 100.0)
    c_disc = 1.0 - 0.3 * (cost_val / 100.0)

    ki_score = round(min(100.0, gap * m_mult * v_mult * c_disc), 1)
    cim, leiras = get_verdict(ki_score)

    st.divider()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🎭 Képmutatás-Index", f"{ki_score} / 100")
    m2.metric("📏 Szó–Tett Rés (S - A)", f"{gap} pont")
    m3.metric("⚖️ Prédikációs Szorzó", f"{m_mult:.2f}x")
    m4.metric("💸 Áldozati Enyhítés", f"{c_disc:.2f}x")

    st.subheader(cim)
    st.info(leiras)

# === 2. FÜL: INTERAKTÍV CHAT DETEKTOR ===
with tab_chat:
    st.subheader("💬 Meséld el a szituációt, és megsaccolom, mi a helyzet!")
    st.write("Írj be egy hétköznapi helyzetet (pl. *„Mindenkinek a klímavédelemről posztolok LinkedInen, de a sarki pékségbe is 3 literes dízel terepjáróval járok”* vagy *„Azt mondtam a szomszédnak, hogy csinos a kalapja, pedig borzalmas”*).")

    if "hypo_messages" not in st.session_state:
        st.session_state.hypo_messages = [
            {
                "role": "assistant",
                "content": "Üdv a Kikötői Erkölcsbíróságon! Írj le egy szituációt (akár saját magadról, akár másról), és kiszámolom, hogy ez még csak **normál társadalmi kenőanyag**, vagy már **Piszkos Fred is elpirulna tőle**!"
            }
        ]

    # Gyors példagombok, hogy egy kattintással ki lehessen próbálni
    ex1, ex2, ex3 = st.columns(3)
    sample_prompt = None
    if ex1.button("🥗 Diéta & Éjféli hűtő"):
        sample_prompt = "Napközben mindenkinek a tiszta étkezésről prédikálok az irodában, de éjfélkor titokban megeszek fél tepsi zserbót."
    if ex2.button("🎩 Udvariasság a szomszéddal"):
        sample_prompt = "Azt mondtam a szomszédnak a liftben, hogy milyen remekül néz ki, pedig látszott rajta, hogy most kelt fel."
    if ex3.button("🌍 Zöld LinkedIn posztok & SUV"):
        sample_prompt = "Nyilvánosan elítélem a környezetszennyező cégeket LinkedInen, miközben minden hétvégén fapados repülővel járok városnézésre."

    for msg in st.session_state.hypo_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input("Írd ide a szituációt...")
    prompt_to_process = sample_prompt if sample_prompt else user_input

    if prompt_to_process:
        st.session_state.hypo_messages.append({"role": "user", "content": prompt_to_process})
        with st.chat_message("user"):
            st.markdown(prompt_to_process)

        res = analyze_chat_scenario(prompt_to_process)
        cim, rejtő_szoveg = get_verdict(res["score"])

        reply = f"""
### {res['kategoria']}
**Becsült Képmutatás-Index:** `{res['score']} / 100` *(Kinyilatkoztatott elv: ~{res['stated']}% vs. Tényleges tett: ~{res['action']}%)*

**{cim}**  
{rejtő_szoveg}
"""
        st.session_state.hypo_messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)
