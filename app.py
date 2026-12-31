import os
import json
import streamlit as st

try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

st.set_page_config(page_title="Képmutatás-Index & Társadalmi Norma Mérő", page_icon="🎭", layout="wide")

# --- KOMOLY KÖZGAZDASÁGTANI KÉPLET ---
def calculate_hypocrisy_index(s_val: float, a_val: float, judge_val: float, pub_val: float, cost_val: float) -> dict:
    gap = max(0.0, s_val - a_val)
    m_mult = 1.0 + 0.5 * (judge_val / 100.0)   # Prédikációs / kioktatási szorzó (1.0 - 1.5)
    v_mult = 1.0 + 0.4 * (pub_val / 100.0)     # Kirakat / Virtue Signaling szorzó (1.0 - 1.4)
    c_disc = 1.0 - 0.3 * (cost_val / 100.0)    # Áldozati költség enyhítés (0.7 - 1.0)

    ki_score = round(min(100.0, gap * m_mult * v_mult * c_disc), 1)
    return {
        "score": ki_score,
        "gap": round(gap, 1),
        "m_mult": round(m_mult, 2),
        "v_mult": round(v_mult, 2),
        "c_disc": round(c_disc, 2)
    }

def get_fallback_verdict(score: float):
    if score < 15:
        return (
            "🟢 0–14 pont: Sztoikus Szent vagy Vanek úr",
            "Itt kérem nincs semmi látnivaló. Amit mondasz, azt teszed, sőt néha még többet is. "
            "Piszkos Fred két lépés távolságot tartana tőled, nehogy átragadjon rá a becsület."
        )
    elif score < 35:
        return (
            "🟡 15–34 pont: Normál Társadalmi Norma (Kegyes Kenőanyag)",
            "Ez nem képmutatás, hanem a civilizáció túlélési eszköze. Olyan, mint amikor azt mondod a főnöknek, "
            "hogy 'milyen érdekes prezentáció volt', miközben a lelked a Szingapúri kikötőben süllyed el."
        )
    elif score < 65:
        return (
            "🟠 35–64 pont: Fülig Jimmy-féle Rugalmas Erkölcs",
            "Itt már rezeg a léc! Az elveid szilárdak, mint a szikla – egészen addig, amíg nem kell érte fizetni "
            "vagy lemondani a második adag pacalról. Másoknál szigorúan számonkéred, magadnak felmentést adsz."
        )
    else:
        return (
            "🔴 65–100 pont: Piszkos Fred-szintű Kőkemény Képmutatás",
            "Ez már a kettős mérce olimpiai bajnoki címe. Miközben a fedélzeten a mértékletességről szónokolsz, "
            "a kabinban már csapolod a kapitány rumoshordóját – és még te vagy felháborodva, ha valaki szimatol."
        )

# --- 1. MOTOR: TÖBBSZEREPLŐS AI ELEMZŐ (GEMINI STRUCTURED JSON) ---
def analyze_with_ai(text: str, api_key: str) -> dict:
    client = genai.Client(api_key=api_key)
    system_prompt = """
    Te egy viselkedésgazdaságtani elemző vagy, aki Rejtő Jenő (Piszkos Fred, Fülig Jimmy, Vanek úr) stílusában fogalmaz,
    de a háttérben kőkemény közgazdaságtani paramétereket (Stated vs. Revealed Preference) becsülsz meg.
    
    FONTOS: Mindig külön-külön elemezd a történetben szereplő személyeket! Ne mosd össze őket!
    Aki hangosan kimondja a valóságot, az NEM képmutató (hanem radikálisan őszinte, alacsony pontszámmal).
    Aki kifelé mást mutat, mint amit a háttérben/asztal alatt tesz, annak magasabb a pontszáma.

    Adj vissza KIZÁRÓLAG egy érvényes JSON objektumot az alábbi szerkezettel:
    {
      "szereplok": [
        {
          "nev": "Szereplő megnevezése (pl. Férj / Mesélő, Feleség, Főnök)",
          "s_val": 0-100 közötti szám (Kinyilatkoztatott elv / kifelé mutatott kép),
          "a_val": 0-100 közötti szám (Tényleges tett az adott elvvel kapcsolatban: ha kifelé áhítatot/szabálykövetést mutat, de a háttérben/asztal alatt vagy tetteivel ezt szabotálja, akkor az a_val MINDIG LEGYEN KISEBB mint az s_val, pl. 20-35!),
          "judge_val": 0-100 közötti szám (Mások számonkérése / rosszallása),
          "pub_val": 0-100 közötti szám (Kirakat-effektus / látszat fenntartása: ha valaki NYÍLTAN, hangosan kimondja az igazat és nem játszik szerepet, akkor a pub_val és az s_val legyen ALACSONY, pl. 10-25, mert az őszinteség a képmutatás ellentéte!),
          "cost_val": 0-100 közötti szám (Áldozati költség / biológiai vagy anyagi kényszer, pl. nagy éhség vagy fájdalom – ez enyhítő körülmény a képletben),
          "indoklas": "1-2 mondatos Rejtő Jenő-stílusú, szellemes értékelés erről az adott szereplőről."
        }
      ],
      "osszegzes": "2-3 mondatos Rejtő-stílusú végső ítélet arról, ki volt itt a valódi képmutató és ki a Vanek úr."
    }
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=text,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            temperature=0.7
        )
    )
    data = json.loads(response.text)
    
    eredmeny_lista = []
    for sz in data["szereplok"]:
        math_res = calculate_hypocrisy_index(
            sz["s_val"], sz["a_val"], sz["judge_val"], sz["pub_val"], sz["cost_val"]
        )
        eredmeny_lista.append({
            "nev": sz["nev"],
            "math": math_res,
            "params": sz,
            "indoklas": sz["indoklas"]
        })

    return {
        "forras": "🤖 Többszereplős AI Viselkedésgazdaságtani Elemzés (Gemini 3.5)",
        "szereplok": eredmeny_lista,
        "osszegzes": data["osszegzes"]
    }

# --- 2. MOTOR: TARTALÉK HEURISZTIKUS MOTOR (HA NINCS API KULCS) ---
def analyze_fallback(text: str) -> dict:
    t = text.lower()
    contrast_hits = sum(1 for w in ["de ", "közben", "viszont", "mégis", "miközben", "titokban", "kivéve"] if w in t)
    preach_hits = sum(1 for w in ["hirdet", "prédikál", "elítél", "posztol", "követel", "oktat", "hangsúlyoz", "elvem"] if w in t)

    s_val = min(95, 60 + preach_hits * 15)
    a_val = max(15, 55 - contrast_hits * 20)
    judge_val = min(90, 30 + preach_hits * 25)
    pub_val = 75 if any(x in t for x in ["poszt", "linkedin", "facebook", "insta", "mindenkinek"]) else 30
    cost_val = 30

    math_res = calculate_hypocrisy_index(s_val, a_val, judge_val, pub_val, cost_val)
    cim, leiras = get_fallback_verdict(math_res["score"])
    return {
        "forras": "⚙️ Beépített Tartalék Motor (Adj meg AI kulcsot az oldalsávon a mélyebb elemzéshez!)",
        "math": math_res,
        "params": {"s_val": s_val, "a_val": a_val, "judge_val": judge_val, "pub_val": pub_val, "cost_val": cost_val},
        "szoveg": f"**{cim}**\n\n{leiras}"
    }

# --- OLDALSÁV: API KULCS KEZELÉS (.env / secrets + Kézi bevitel) ---
with st.sidebar:
    st.header("🔑 AI Motor Beállítása")
    env_key = os.getenv("GEMINI_API_KEY", "")
    if not env_key and "GEMINI_API_KEY" in st.secrets:
        env_key = st.secrets["GEMINI_API_KEY"]

    user_api_key = st.text_input(
        "Gemini API Kulcs (opcionális):",
        value=env_key,
        type="password",
        help="Ha megadod, a valódi AI elemzi az iróniát és a szubtextust. Ha üres, a tartalék képlet-motor fut."
    )
    if user_api_key and GENAI_AVAILABLE:
        st.success("🟢 Valódi AI Elemző aktív!")
    else:
        st.info("🟡 Tartalék heurisztikus motor aktív.")

# --- FŐOLDAL ---
st.title("🎭 Képmutatás-Index & Társadalmi Norma Mérő")
st.caption("Stated vs. Revealed Preference • Valódi AI szubtextus-elemző + Komoly közgazdaságtani képlet + Rejtő Jenő diagnózis")

tab_chat, tab_calc, tab_survival, tab_trainer = st.tabs([
    "💬 1. AI Képmutatás-Detektor",
    "📊 2. Manuális Képlet-Kalkulátor",
    "🧭 3. Túlélési Stratégia",
    "🎓 4. Szelektív Igazmondás Tréner (AI Edző)"
])


# === 1. FÜL: AI CHAT DETEKTOR ===
with tab_chat:
    st.subheader("💬 Meséld el a szituációt az AI Erkölcsbíróságnak!")

    if "hypo_messages" not in st.session_state:
        st.session_state.hypo_messages = [
            {
                "role": "assistant",
                "content": "Üdv a Kikötői Erkölcsbíróságon! Írj le egy hétköznapi helyzetet (akár finom iróniával, kulcsszavak nélkül), és az AI megbecsüli az 5 viselkedésgazdaságtani változót, majd kiszámolja a **Képmutatás-Indexet**!"
            }
        ]

    ex1, ex2, ex3 = st.columns(3)
    sample_prompt = None
    if ex1.button("💼 Vállalati Work-Life Balance"):
        sample_prompt = "Tegnap tartottam egy lelkesítő előadást a csapatnak a munka-magánélet egyensúly fontosságáról, aztán este fél 11-kor kiosztottam nekik a hétvégi sürgős feladatokat."
    if ex2.button("🎩 Kegyes udvariasság"):
        sample_prompt = "Azt mondtam a szomszédnak a liftben, hogy milyen remekül fest, pedig látszott rajta, hogy három napja nem aludt."
    if ex3.button("🌍 Zöld LinkedIn & Magánrepülő"):
        sample_prompt = "Minden héten posztolok a fenntarthatóságról LinkedInen, de egy 40 perces belföldi tárgyalásra is magángéppel repülök."

    for msg in st.session_state.hypo_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input("Írd ide a szituációt...")
    prompt_to_process = sample_prompt if sample_prompt else user_input

    if prompt_to_process:
        st.session_state.hypo_messages.append({"role": "user", "content": prompt_to_process})
        with st.chat_message("user"):
            st.markdown(prompt_to_process)

        with st.spinner("Az Erkölcsbíróság külön-külön mérlegre teszi a szereplőket..."):
            if user_api_key and GENAI_AVAILABLE:
                try:
                    res = analyze_with_ai(prompt_to_process, user_api_key)
                except Exception as e:
                    st.warning(f"AI hiba történt ({e}), átváltottam a tartalék motorra.")
                    fb = analyze_fallback(prompt_to_process)
                    res = {
                        "forras": fb["forras"],
                        "szereplok": [{"nev": "Főszereplő", "math": fb["math"], "params": fb["params"], "indoklas": fb["szoveg"]}],
                        "osszegzes": "Tartalék üzemmód: adj meg érvényes AI kulcsot a többszereplős bontáshoz."
                    }
            else:
                fb = analyze_fallback(prompt_to_process)
                res = {
                    "forras": fb["forras"],
                    "szereplok": [{"nev": "Főszereplő", "math": fb["math"], "params": fb["params"], "indoklas": fb["szoveg"]}],
                    "osszegzes": "Tartalék üzemmód: adj meg AI kulcsot a többszereplős bontáshoz."
                }

        reply_parts = [f"*{res['forras']}*\n"]
        for sz in res["szereplok"]:
            sc = sz["math"]["score"]
            ikon = "🟢" if sc < 20 else ("🟡" if sc < 40 else ("🟠" if sc < 65 else "🔴"))
            p = sz["params"]
            reply_parts.append(
                f"### {ikon} {sz['nev']}: **{sc} / 100 pont**\n"
                f"{sz['indoklas']}\n"
                f"*Paraméterek: Elv `{p['s_val']}%` | Tett `{p['a_val']}%` | Számonkérés `{p['judge_val']}%` | Kirakat `{p['pub_val']}%` | Áldozat `{p['cost_val']}%`*\n"
            )
        reply_parts.append(f"---\n**⚖️ Kikötői Ítélet:** {res['osszegzes']}")
        reply = "\n".join(reply_parts)

        st.session_state.hypo_messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)

# === 2. FÜL: MANUÁLIS KALKULÁTOR ===
with tab_calc:
    st.subheader("Számold ki kézzel a Képmutatás-Indexet!")
    c1, c2 = st.columns(2)
    with c1:
        s_val = st.slider("📢 Kinyilatkoztatott Elv erőssége (S):", 0, 100, 85)
        a_val = st.slider("🏃 Tényleges Cselekvés (A):", 0, 100, 30)
        cost_val = st.slider("💸 Áldozati Költség (C):", 0, 100, 25)
    with c2:
        judge_val = st.slider("⚖️ Kioktatási Faktor:", 0, 100, 70)
        pub_val = st.slider("📸 Kirakat-effektus (Virtue Signaling):", 0, 100, 60)

    calc_res = calculate_hypocrisy_index(s_val, a_val, judge_val, pub_val, cost_val)
    cim, leiras = get_fallback_verdict(calc_res["score"])

    st.divider()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🎭 Képmutatás-Index", f"{calc_res['score']} / 100")
    m2.metric("📏 Szó–Tett Rés (S - A)", f"{calc_res['gap']} pont")
    m3.metric("⚖️ Prédikációs Szorzó", f"{calc_res['m_mult']}x")
    m4.metric("💸 Áldozati Enyhítés", f"{calc_res['c_disc']}x")

    st.subheader(cim)
    st.info(leiras)
# === 3. FÜL: TÚLÉLÉSI STRATÉGIA KÉPMUTATÓK TENGERÉN ===
with tab_survival:
    st.header("🧭 Túlélési Stratégia Képmutatók Tengerén")
    st.write("A játékelmélet szerint a képmutatás leleplezésének mindig van **tranzakciós költsége**. Állítsd be a helyzetet, és nézd meg, mikor érdemes kardot rántani, és mikor érdemes Vanek úrként mosolyogva hátradőlni!")

    s_col1, s_col2 = st.columns(2)
    with s_col1:
        partner_type = st.selectbox(
            "🎭 Ki ül veled szemben az asztalnál?",
            [
                "Covert (rejtett) nárcisztikus rokon / anyós",
                "Közeli családtag (pl. gyerek, házastárs)",
                "Munkahelyi főnök / üzleti partner",
                "Távoli ismerős / szomszéd / LinkedIn-huszár"
            ],
            key="surv_partner"
        )
        stake_level = st.slider("💰 Mekkora a tét számodra? (Pénz, méltóság, szabadidő):", 0, 100, 40, key="surv_stake")

    with s_col2:
        audience = st.radio(
            "👀 Kik vannak jelen?",
            [
                "Négyszemközt vagytok (nincs közönség)",
                "Nagyközönség / egész család / céges értekezlet (színpad)"
            ],
            key="surv_aud"
        )
        peace_value = st.slider("🕊️ Mennyit ér most neked a családi / munkahelyi béke?", 0, 100, 75, key="surv_peace")

    st.divider()

    # DÖNTÉSI MÁTRIX ÉS REJTŐ-STRATÉGIA
    is_public = audience.startswith("Nagyközönség")
    is_narc = partner_type.startswith("Covert")

    if is_narc and is_public:
        strategia_cim = "🛡️ Stratégia: A 'Szürke Szikla' (Gray Rock) + Belső Röhögés"
        szin = "warning"
        tanacs = (
            "**TILOS a nyílt leleplezés!** Egy covert nárcisztikus a nyilvánosság előtt azonnal áldozatot játszik, "
            "és téged állít be az érzéketlen szörnyetegnek. Olyan ez, mint Piszkos Freddel kártyázni a kikötői kocsmában: "
            "ha rászólsz, hogy csal, ő borítja rád az asztalt és még te fizeted a cehhet.\n\n"
            "* **Mit mondj?** Semleges, rövid, udvarias közhelyeket (*„De jó, hogy így alakult”*, *„Köszönjük a meghívást”*).\n"
            "* **Mit nyerhetsz?** Megőrzöd az energiádat, nem adsz neki muníciót, belül pedig pontosan átlátod a színdarabot."
        )
    elif stake_level >= 75 and not is_narc:
        strategia_cim = "⚔️ Stratégia: Kőkemény Határhúzás (Négyszemközt, tényekkel)"
        szin = "error"
        tanacs = (
            "**Itt már túl magas a saját költséged!** Ha a másik fél kettős mércéje a te pénzedet, idődet vagy méltóságodat "
            "veszélyezteti, nem szabad statisztálnod.\n\n"
            "* **Hogyan csináld?** Ne a „képmutató” szót használd, hanem száraz pénzügyi/ténybeli ellentmondást mutass "
            "(*„Múlt héten X-et beszéltünk, most Y történik – én ebben nem tudok részt venni”*).\n"
            "* **Hol?** Lehetőleg négyszemközt, hogy ne kényszerítsd a másikat nyilvános arcvesztésre."
        )
    elif partner_type.startswith("Közeli családtag") and not is_public:
        strategia_cim = "🪞 Stratégia: A Szelíd Tükör (Humorral és öniróniával)"
        szin = "success"
        tanacs = (
            "**Ez a legjobb terep az őszinteségre!** Négyszemközt (pl. a fiaddal vagy a feleségeddel egy nyugodt pillanatban) "
            "a közönség hiánya miatt nincs kényszer a szerepjátékra.\n\n"
            "* **Hogyan csináld?** Egy Kabos Gyulás vagy Rejtő-stílusú félmosollyal jelezd, hogy átlátsz a szitán "
            "(*„Látom, ma megint a díszdobozos bonbon-üzemmód ment a vendégeknek”*).\n"
            "* **Eredmény:** Nem lesz belőle háború, mégis elülteted a valóság magját."
        )
    else:
        strategia_cim = "🎩 Stratégia: Vanek úr-féle Csendes Derű (Kegyes Kenőanyag)"
        szin = "info"
        tanacs = (
            "**Ne pazarolj drága lőszert verébre!** Ha alacsony a tét és fontos a béke, a társadalmi színjáték csak "
            "ártalmatlan kenőanyag.\n\n"
            "* **Mit tegyél?** Bólints egyet, mosolyogj, és gondolj arra, hogy ez csak egy 15 perces színdarab, "
            "amiben te vagy a legokosabb néző a páholyban."
        )

    st.subheader(strategia_cim)
    if szin == "warning":
        st.warning(tanacs)
    elif szin == "error":
        st.error(tanacs)
    elif szin == "success":
        st.success(tanacs)
    else:
        st.info(tanacs)

    st.divider()
    st.subheader("💬 Gyors Diplomáciai Fordító (Hogyan mondd ki őszintén, balhé nélkül?)")
    st.table({
        "🤬 Amit valójában gondolsz (100% őszinteség)": [
            "„Karácsonykor féltél a bacilusoktól, most meg hirtelen meggyógyultál?”",
            "„Megböktél az asztal alatt, hogy fogjam rövidre az imát!”",
            "„Csak a barátnőd előtt játszod itt a mintagyereket!”",
            "„Ez az egész csak egy képmutató színjáték.”"
        ],
        "🎩 Amit Vanek úr mond (0% képmutatás, 100% túlélés)": [
            "„Örülök, hogy ma már jobban érzed magad és tudunk találkozni.”",
            "„Kívánok mindenkinek áldott, békés új évet – jó étvágyat!”",
            "„Jó látni, hogy ilyen remek formában vagy ma este.”",
            "„Érdekes nézőpont, maradjunk ennyiben.”"
        ]
    })
# === 4. FÜL: SZELEKTÍV IGAZMONDÁS & DISZKRÉCIÓ AI TRÉNER ===
with tab_trainer:
    st.header("🎓 Szelektív Igazmondás Tréner: Hogyan maradj 100% őszinte balhé nélkül?")
    st.write("A legtöbb ember azt hiszi, csak két út van: **nyersen kimondani mindent** (robbanás) vagy **képmutatóan hazudni** (önfeladás). Pedig létezik a harmadik út: a **Sztoikus Diszkréció** (amit kimondasz, az 100% igaz, csak nem olvasod fel a teljes vádiratot).")

    # 1. ELMÉLETI ALAPVETÉS (3 OSZLOP)
    tr1, tr2, tr3 = st.columns(3)
    tr1.error("**💥 1. Nyers Igazság-bomba**\n\n*„Karácsonykor féltél a bacilusoktól, most meg hirtelen meggyógyultál?”*\n\n**Eredmény:** 0% hazugság, de 100% családi háború – és téged állítanak be szörnyetegnek.")
    tr2.warning("**🎭 2. Képmutató Hízelgés**\n\n*„Annyira megértettem a karácsonyi óvatosságodat, csodálatos vagy!”*\n\n**Eredmény:** Béke van, de meghazudtoltad önmagad, és belülről emészt az undor.")
    tr3.success("**🎩 3. Szelektív Igazmondás**\n\n*„Örülök, hogy ma már jobban érzed magad és itt vagyunk.”*\n\n**Eredmény:** **0% hazugság** (tényleg örülsz, hogy le van tudva / találkoztok), **0% hízelgés**, és **100% nyugalom**.")

    st.divider()
    st.subheader("🏋️‍♂️ Interaktív AI Kommunikációs Edzőterem")
    st.write("Válassz egy provokatív helyzetet (vagy írj egy sajátot), írd le, **mit válaszolnál neki**, és az AI edző kiértékeli: sikerült-e elkerülni mind a hazugságot, mind a robbanást!")

    # Gyakorló szituációk
    TRAIN_SCENARIOS = [
        "👵 Covert nárcisztikus anyósod szilveszterkor így fogad: 'Jaj, olyan érzékeny az egészségem, karácsonykor is majdnem belehaltam a vírusveszélybe, de értetek ma mindent feláldozok!'",
        "🍽️ Az ebédlőasztalnál a feleséged az asztal alatt megrúgja a lábad, hogy hagyd abba az imát, majd később négyszemközt számonkéri: 'Miért kellett mindenkinek elmondanod, hogy miattam rövidíted le?'",
        "👦 A fiad a barátnője előtt áradozik arról, milyen szuper a családi összhang, majd amikor a lány kimegy a mosdóba, feszülten odaszól neked: 'Ugye ma nem fogsz megint okoskodni?'",
        "💼 Egy üzleti partner vagy rokon dicsekszik egy nyilvánvalóan eltúlzott, képmutató jótékonykodásával, és várja, hogy megdicsérd."
    ]

    selected_scen = st.selectbox("🎯 Válassz gyakorló szituációt:", TRAIN_SCENARIOS, key="tr_scen_sel")

    if "trainer_messages" not in st.session_state:
        st.session_state.trainer_messages = [
            {
                "role": "assistant",
                "content": "Üdv az edzőteremben! Válassz fentről egy szituációt, és írd le ide a chatbe, **mit mondanál pontosan** ebben a helyzetben. Megnézem, mennyi benne a *hazugság*, mennyi a *robbanásveszély*, és adok egy tökéletes, **Vanek úr-kompatibilis** alternatívát!"
            }
        ]

    for msg in st.session_state.trainer_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_reply = st.chat_input("Írd ide a válaszodat a szituációra...")

    if user_reply:
        st.session_state.trainer_messages.append({"role": "user", "content": f"**Szituáció:** *{selected_scen[:45]}...*\n\n**Az én válaszom:** „{user_reply}”"})
        with st.chat_message("user"):
            st.markdown(f"**Az én válaszom:** „{user_reply}”")

        with st.spinner("Az AI kommunikációs edző elemzi a mondatodat..."):
            if user_api_key and GENAI_AVAILABLE:
                try:
                    client = genai.Client(api_key=user_api_key)
                    tr_prompt = f"""
                    Te egy sztoikus kommunikációs edző és viselkedésgazdaságtani mentor vagy, Rejtő Jenő finom humorával.
                    A tanuló (egy 59 éves, egyenes, őszinte, volt pénzügyi vezető) azt gyakorolja, hogyan használja a
                    SZELEKTÍV IGAZMONDÁST (diszkréciót): vagyis úgy válaszoljon egy képmutató helyzetben, hogy:
                    1. EGYETLEN HAZUG vagy hízelgő szó se legyen benne (0% képmutatás).
                    2. Ne robbantson ki felesleges háborút (alacsony konfliktus-költség).

                    Szituáció: {selected_scen}
                    A tanuló tervezett válasza: "{user_reply}"

                    Értékeld a válaszát 3 szempontból (0-100% skálán) és adj konkrét, azonnal használható,
                    0% hazugságot tartalmazó "Vanek úr-féle" mondatjavaslatot! Legyél támogató, gyakorlatias és szellemes.
                    """
                    resp = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=tr_prompt
                    )
                    coach_feedback = resp.text
                except Exception as e:
                    coach_feedback = f"⚠️ AI hiba ({e}). Tipp: Próbálj meg egy rövid, tényszerű mondatot, amiben nincs minősítés (pl. *'Értem, örülök, hogy itt vagyunk'*)."
            else:
                coach_feedback = (
                    "⚙️ **Tartalék Edző Mód (Adj meg AI kulcsot a személyre szabott elemzéshez!):**\n\n"
                    "Ellenőrizd a mondatodat két kérdéssel:\n"
                    "1. **Van benne olyan állítás, amit nem gondolsz komolyan?** (Ha igen, az hízelgés/képmutatás – húzd ki!)\n"
                    "2. **Tartalmaz vádiratot vagy számonkérést?** (Ha igen, az robbanást okoz – vedd ki belőle a 'miért' és 'bezzeg' szavakat!)"
                )

        st.session_state.trainer_messages.append({"role": "assistant", "content": coach_feedback})
        with st.chat_message("assistant"):
            st.markdown(coach_feedback)
