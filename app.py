import os
import json
import streamlit as st

try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

st.set_page_config(page_title="Képmutatás-Index & Erkölcsi Bizonyítvány", page_icon="🎭", layout="wide")

def clear_field(key_name: str):
    if key_name in st.session_state:
        st.session_state[key_name] = ""

# --- KOMOLY KÖZGAZDASÁGTANI KÉPLET ---
def calculate_hypocrisy_index(s_val: float, a_val: float, judge_val: float, pub_val: float, cost_val: float) -> dict:
    gap = max(0.0, s_val - a_val)
    m_mult = 1.0 + 0.5 * (judge_val / 100.0)
    v_mult = 1.0 + 0.4 * (pub_val / 100.0)
    c_disc = 1.0 - 0.3 * (cost_val / 100.0)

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

# --- 1. MOTOR: TÖBBSZEREPLŐS AI ELEMZŐ + KERESZTÉNY ETIKAI BIZONYÍTVÁNY ---
def analyze_with_ai(text: str, api_key: str) -> dict:
    client = genai.Client(api_key=api_key)
    system_prompt = """
    Te egy viselkedésgazdaságtani elemző és erkölcsbíró vagy, aki Rejtő Jenő (Piszkos Fred, Fülig Jimmy, Vanek úr)
    finom, önironikus humorával fogalmaz, de értékrendjében a KERESZTÉNY ETIKAI ALAPÉRTÉKEKET
    (igazmondás, felebaráti szeretet/irgalom, békességre törekvés, álszentség kerülése – 'igazságot szólván szeretetben') veszi mércéül.

    Mindig külön-külön elemezd és osztályozd (1-től 10-ig, ahol a 10 a legjobb!) a történet szereplőit!
    Pontos szereplő-azonosítás: figyelj, ki kinek a rokona, és kire vonatkoznak a jelzők!

    Adj vissza KIZÁRÓLAG egy érvényes JSON objektumot az alábbi szerkezettel:
    {
      "szereplok": [
        {
          "nev": "Szereplő megnevezése (pl. Férj / Mesélő, Feleség, Anyós, Fiú)",
          "s_val": 0-100 közötti szám (Kinyilatkoztatott elv / kifelé mutatott kép),
          "a_val": 0-100 közötti szám (Tényleges tett az adott elvvel kapcsolatban: ha kifelé áhítatot/szabálykövetést mutat, de a háttérben szabotálja, akkor legyen KISEBB mint az s_val, pl. 20-35!),
          "judge_val": 0-100 közötti szám (Mások számonkérése / ítélkezés),
          "pub_val": 0-100 közötti szám (Kirakat-effektus: ha NYÍLTAN, őszintén kimondja az igazat, akkor legyen ALACSONY, pl. 10-25!),
          "cost_val": 0-100 közötti szám (Áldozati költség / kényelmetlenség),
          "jegy_oszinteseg": 1-10 egész szám (10 = teljesen egyenes, hamisságtól mentes),
          "jegy_diszkrecio": 1-10 egész szám (10 = az igazságot szeretetben, tapintattal képviseli),
          "jegy_alszentseg_mentes": 1-10 egész szám (10 = 0% képmutatás, 1 = farizeusi kirakat-viselkedés),
          "jegy_irgalom": 1-10 egész szám (10 = megértő, felebaráti szeretet),
          "jegy_bekesseg": 1-10 egész szám (10 = békét épít felesleges rombolás nélkül),
          "indoklas": "2 mondatos Rejtő Jenő-stílusú, szellemes értékelés erről az adott szereplőről."
        }
      ],
      "osszegzes": "2-3 mondatos Rejtő-stílusú, mégis építő keresztény-sztoikus végső ítélet a történetről."
    }
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=text,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                temperature=0.7
            )
        )
    except Exception:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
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
        jegyek = [
            sz.get("jegy_oszinteseg", 5),
            sz.get("jegy_diszkrecio", 5),
            sz.get("jegy_alszentseg_mentes", 5),
            sz.get("jegy_irgalom", 5),
            sz.get("jegy_bekesseg", 5)
        ]
        atlag = round(sum(jegyek) / len(jegyek), 2)
        eredmeny_lista.append({
            "nev": sz["nev"],
            "math": math_res,
            "params": sz,
            "atlag": atlag,
            "indoklas": sz["indoklas"]
        })

    return {
        "forras": "🤖 Többszereplős AI Viselkedésgazdaságtani & Erkölcsi Bizonyítvány",
        "szereplok": eredmeny_lista,
        "osszegzes": data["osszegzes"]
    }
# --- 2. MOTOR: TARTALÉK HEURISZTIKUS MOTOR ---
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
        "forras": "⚙️ Beépített Tartalék Motor",
        "math": math_res,
        "params": {
            "s_val": s_val, "a_val": a_val, "judge_val": judge_val, "pub_val": pub_val, "cost_val": cost_val,
            "jegy_oszinteseg": 6, "jegy_diszkrecio": 6, "jegy_alszentseg_mentes": 5, "jegy_irgalom": 6, "jegy_bekesseg": 6
        },
        "szoveg": f"**{cim}**\n\n{leiras}"
    }

# --- OLDALSÁV: API KULCS KEZELÉS ---
with st.sidebar:
    st.header("🔑 AI Motor Beállítása")
    env_key = os.getenv("GEMINI_API_KEY", "")
    if not env_key and "GEMINI_API_KEY" in st.secrets:
        env_key = st.secrets["GEMINI_API_KEY"]

    user_api_key = st.text_input(
        "Gemini API Kulcs (opcionális):",
        value=env_key,
        type="password"
    )
    if user_api_key and GENAI_AVAILABLE:
        st.success("🟢 Valódi AI Elemző aktív!")
    else:
        st.info("🟡 Tartalék heurisztikus motor aktív.")

# --- FŐOLDAL ---
st.title("🎭 Képmutatás-Index & Keresztény Erkölcsi Bizonyítvány")
st.caption("Stated vs. Revealed Preference • Többszereplős AI Osztályozó + Túlélési Stratégia + Szelektív Igazmondás Tréner")

tab_chat, tab_calc, tab_survival, tab_trainer, tab_diploma = st.tabs([
    "💬 1. AI Bizonyítvány & Detektor",
    "📊 2. Manuális Képlet-Kalkulátor",
    "🧭 3. Túlélési Stratégia",
    "🎓 4. Szelektív Igazmondás Tréner",
    "📜 5. Hivatalos Kikötői Diploma"
])


# === 1. FÜL: TÖBBSZEREPLŐS AI DETEKTOR & BIZONYÍTVÁNY ===
with tab_chat:
    st.subheader("💬 Meséld el a szituációt, és kiosztjuk a 10-es bizonyítványokat!")

    if "hypo_messages" not in st.session_state:
        st.session_state.hypo_messages = [
            {
                "role": "assistant",
                "content": "Üdv a Kikötői Erkölcsbíróságon! Írj le egy családi vagy hétköznapi helyzetet, és szereplőnként kiszámolom a **Képmutatás-Indexet**, valamint kiállítom az **5 tantárgyas erkölcsi bizonyítványt** (1–10-es skálán)!"
            }
        ]

    ex1, ex2, ex3 = st.columns(3)
    sample_prompt = None
    if ex1.button("💼 Vállalati Work-Life Balance", key="ex_btn1"):
        sample_prompt = "Tegnap tartottam egy lelkesítő előadást a csapatnak a munka-magánélet egyensúly fontosságáról, aztán este fél 11-kor kiosztottam nekik a hétvégi sürgős feladatokat."
    if ex2.button("🎩 Kegyes udvariasság", key="ex_btn2"):
        sample_prompt = "Azt mondtam a szomszédnak a liftben, hogy milyen remekül fest, pedig látszott rajta, hogy három napja nem aludt."
    if ex3.button("🌍 Zöld LinkedIn & Magánrepülő", key="ex_btn3"):
        sample_prompt = "Minden héten posztolok a fenntarthatóságról LinkedInen, de egy 40 perces belföldi tárgyalásra is magángéppel repülök."

    user_input = st.text_area("✍️ Írd ide a szituációt:", height=90, key="detektor_input_box")

    d_col1, d_col2 = st.columns([1, 1])
    run_detektor = d_col1.button("⚖️ Szituáció Elemzése & Osztályozás", key="detektor_run_btn", type="primary")
    d_col2.button("🗑️ Szöveg törlése (Új kérdés)", key="det_clear_btn", on_click=clear_field, args=("detektor_input_box",))

    prompt_to_process = sample_prompt if sample_prompt else (user_input if run_detektor else None)

    if prompt_to_process and prompt_to_process.strip():
        st.session_state.hypo_messages.append({"role": "user", "content": prompt_to_process})

        with st.spinner("Az Erkölcsbíróság külön-külön osztályozza a szereplőket..."):
            if user_api_key and GENAI_AVAILABLE:
                try:
                    res = analyze_with_ai(prompt_to_process, user_api_key)
                except Exception as e:
                    st.warning(f"AI hiba történt ({e}), átváltottam a tartalék motorra.")
                    fb = analyze_fallback(prompt_to_process)
                    res = {
                        "forras": fb["forras"],
                        "szereplok": [{"nev": "Főszereplő", "math": fb["math"], "params": fb["params"], "atlag": 5.8, "indoklas": fb["szoveg"]}],
                        "osszegzes": "Tartalék üzemmód."
                    }
            else:
                fb = analyze_fallback(prompt_to_process)
                res = {
                    "forras": fb["forras"],
                    "szereplok": [{"nev": "Főszereplő", "math": fb["math"], "params": fb["params"], "atlag": 5.8, "indoklas": fb["szoveg"]}],
                    "osszegzes": "Tartalék üzemmód."
                }

        reply_parts = [f"*{res['forras']}*\n"]
        for sz in res["szereplok"]:
            sc = sz["math"]["score"]
            atlag = sz.get("atlag", 5.0)
            ikon = "🟢" if sc < 25 else ("🟡" if sc < 50 else ("🟠" if sc < 70 else "🔴"))
            p = sz["params"]

            reply_parts.append(
                f"### {ikon} {sz['nev']} — Képmutatás: **{sc} / 100** | 🎓 Bizonyítvány Átlag: **{atlag} / 10**\n"
                f"{sz['indoklas']}\n\n"
                f"| 💎 Őszinteség | 🕊️ Diszkréció | 🎭 Álszentség-mentes | 🤝 Irgalom | ☮️ Békesség | **⭐ ÁTLAG** |\n"
                f"| :---: | :---: | :---: | :---: | :---: | :---: |\n"
                f"| **{p.get('jegy_oszinteseg', '-')}/10** | **{p.get('jegy_diszkrecio', '-')}/10** | **{p.get('jegy_alszentseg_mentes', '-')}/10** | **{p.get('jegy_irgalom', '-')}/10** | **{p.get('jegy_bekesseg', '-')}/10** | **{atlag} / 10** |\n"
            )
        reply_parts.append(f"---\n**⚖️ Kikötői Ítélet:** {res['osszegzes']}")
        reply = "\n".join(reply_parts)

        st.session_state.hypo_messages.append({"role": "assistant", "content": reply})

    st.divider()
    for msg in reversed(st.session_state.hypo_messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    # --- FELLEBBEZÉS / VÉDEKEZÉS AZ 1. FÜLÖN ---
    if len(st.session_state.hypo_messages) > 1:
        with st.expander("⚖️ Igazságtalan volt a bíróság? Nyújts be Fellebbezést / Védőbeszédet!"):
            appeal_1 = st.text_area(
                "🗣️ Írd le a védekezésedet (miért nem volt igazságos az előző pontozás?):",
                placeholder="Pl.: De hiszen én nem mondtam ki hangosan, amit gondoltam, csak jó szándékkal próbáltam...",
                height=80,
                key="appeal_box_1"
            )
            if st.button("⚖️ Fellebbezés beküldése & Ítélet felülvizsgálata", key="appeal_btn_1"):
                if appeal_1.strip():
                    last_ai_verdict = st.session_state.hypo_messages[-1]["content"]
                    st.session_state.hypo_messages.append({"role": "user", "content": f"**⚖️ FELLEBBEZÉS:** {appeal_1}"})

                    with st.spinner("A Kikötői Fellebbviteli Bíróság újratárgyalja az ügyet..."):
                        if user_api_key and GENAI_AVAILABLE:
                            client = genai.Client(api_key=user_api_key)
                            app_prompt = f"""
                            Te a Kikötői Fellebbviteli Erkölcsbíróság elnöke vagy (Rejtő Jenő finom humorával és keresztény-sztoikus igazságérzettel).
                            Az előző ítéleted ez volt:
                            {last_ai_verdict}

                            A vádlott/résztvevő most benyújtotta a védekezését:
                            "{appeal_1}"

                            Ha jogos az érvelése (pl. félreértetted a szándékát vagy a kontextust), nagyvonalúan, humorral ismerd el,
                            és adj neki KORRIGÁLT Képmutatás-Indexet és KORRIGÁLT 1-10-es jegyeket! Ha továbbra is sántít a védekezés,
                            akkor szellemesen cáfold meg.
                            """
                            try:
                                resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=app_prompt)
                                new_verdict = f"### 🏛️ Fellebbviteli Ítélet (Felülvizsgálat)\n\n{resp.text}"
                            except Exception:
                                resp = client.models.generate_content(model="gemini-3.5-flash", contents=app_prompt)
                                new_verdict = f"### 🏛️ Fellebbviteli Ítélet (Felülvizsgálat)\n\n{resp.text}"
                        else:
                            new_verdict = "🏛️ **Tartalék Felülvizsgálat:** A bíróság tudomásul vette a védekezésedet és enyhítő körülményként rögzítette!"

                    st.session_state.hypo_messages.append({"role": "assistant", "content": new_verdict})
                    st.rerun()

# === 2. FÜL: MANUÁLIS KALKULÁTOR ===
with tab_calc:
    st.subheader("Számold ki kézzel a Képmutatás-Indexet!")
    c1, c2 = st.columns(2)
    with c1:
        s_val = st.slider("📢 Kinyilatkoztatott Elv erőssége (S):", 0, 100, 85, key="calc_s")
        a_val = st.slider("🏃 Tényleges Cselekvés (A):", 0, 100, 30, key="calc_a")
        cost_val = st.slider("💸 Áldozati Költség (C):", 0, 100, 25, key="calc_c")
    with c2:
        judge_val = st.slider("⚖️ Kioktatási Faktor:", 0, 100, 70, key="calc_j")
        pub_val = st.slider("📸 Kirakat-effektus (Virtue Signaling):", 0, 100, 60, key="calc_p")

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
    st.write("A harmadik út: a **Sztoikus & Keresztény Diszkréció** (*„igazságot szólván szeretetben”* – amit kimondasz, az 100% igaz, csak nem olvasod fel a teljes vádiratot).")

    tr1, tr2, tr3 = st.columns(3)
    tr1.error("**💥 1. Nyers Igazság-bomba**\n\n*„Karácsonykor féltél a bacilusoktól, most meg hirtelen meggyógyultál?”*\n\n**Eredmény:** 0% hazugság, de 100% családi háború.")
    tr2.warning("**🎭 2. Képmutató Hízelgés**\n\n*„Annyira megértettem a karácsonyi óvatosságodat, csodálatos vagy!”*\n\n**Eredmény:** Béke van, de meghazudtoltad önmagad.")
    tr3.success("**🎩 3. Szelektív Igazmondás**\n\n*„Örülök, hogy ma már jobban érzed magad és itt vagyunk.”*\n\n**Eredmény:** **0% hazugság**, **0% hízelgés**, **100% nyugalom**.")

    st.divider()
    st.subheader("🏋️‍♂️ Interaktív AI Kommunikációs Edzőterem")

    scen_mode = st.radio(
        "Milyen helyzeten gyakoroljunk?",
        ["✍️ Saját szituációt írok be", "📋 Választok a minták közül"],
        horizontal=True,
        key="tr_mode_sel"
    )

    if scen_mode == "✍️ Saját szituációt írok be":
        selected_scen = st.text_area(
            "📝 Írd le a helyzetet (ki mit mondott vagy tett, amire reagálnod kell):",
            placeholder="Pl.: A feleségem szóvá tette, hogy miért mondtam ki hangosan az asztalnál...",
            height=90,
            key="tr_custom_scen"
        )
    else:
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
                "content": "Üdv az edzőteremben! Írd le fentre a szituációt, alulra pedig a **tervezett válaszodat**, és kielemezzük, van-e benne hazugság vagy robbanásveszély!"
            }
        ]

    user_reply = st.text_input(
        "🗣️ Mit válaszolnál neki pontosan? (Írd ide a mondatodat):",
        placeholder="Pl.: Rendben van. Összeköthetjük valami kirándulással.",
        key="tr_reply_box"
    )

    t_col1, t_col2 = st.columns([1, 1])
    send_tr = t_col1.button("🎯 Válasz kiértékelése az AI Edzővel", key="tr_send_btn", type="primary")
    t_col2.button("🗑️ Mezők törlése (Új helyzet)", key="tr_clear_btn", on_click=lambda: (clear_field("tr_custom_scen"), clear_field("tr_reply_box")))

    if send_tr:
        if not selected_scen.strip() or not user_reply.strip():
            st.warning("⚠️ Írd be a szituációt és a tervezett válaszodat is!")
        else:
            st.session_state.trainer_messages.append({
                "role": "user",
                "content": f"**Szituáció:** *{selected_scen}*\n\n**Az én válaszom:** „{user_reply}”"
            })

            with st.spinner("Az AI kommunikációs edző elemzi a mondatodat..."):
                if user_api_key and GENAI_AVAILABLE:
                    client = genai.Client(api_key=user_api_key)
                    tr_prompt = f"""
                    Te egy sztoikus és keresztény értékrendű kommunikációs edző vagy, Rejtő Jenő finom humorával.
                    A tanuló azt gyakorolja, hogyan használja a SZELEKTÍV IGAZMONDÁST ('igazságot szólván szeretetben'):
                    1. EGYETLEN HAZUG vagy hízelgő szó se legyen benne (0% képmutatás).
                    2. Ne robbantson ki felesleges háborút (alacsony konfliktus-költség).
                    3. ÉRTSD A FINOM IRÓNIÁT ÉS EUFEMIZMUST: Ha valaki finoman, célzással fogalmaz meg egy kényes tényt
                       (pl. 'úgy tűnt, nem ő tervezte a távozást' = nem önszántából ment el), ne vedd szó szerint,
                       hanem értékeld a diplomáciai eleganciát!

                    Szituáció (háttér): {selected_scen}
                    A tanuló kimondott válasza: "{user_reply}"

                    KIZÁRÓLAG 'A tanuló kimondott válasza' mondatot osztályozd 1-10-es jegyekkel (Őszinteség /10, Diszkréció /10, Békesség /10)
                    és adj egy konkrét, 0% hazugságot tartalmazó "Vanek úr-féle" mondatjavaslatot!
                    """


                    Értékeld a válaszát 1-10-es jegyekkel (Őszinteség /10, Diszkréció /10, Békesség /10)
                    és adj egy konkrét, 0% hazugságot tartalmazó "Vanek úr-féle" mondatjavaslatot!
                    """
                    try:
                        resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=tr_prompt)
                        coach_feedback = resp.text
                    except Exception:
                        try:
                            resp = client.models.generate_content(model="gemini-3.5-flash", contents=tr_prompt)
                            coach_feedback = resp.text
                        except Exception as e:
                            coach_feedback = f"⚠️ AI hiba ({e}). Tipp: Maradj a rövid, ténybeli, minősítés nélküli mondatoknál!"
                else:
                    coach_feedback = "⚙️ **Tartalék Edző Mód:** Ellenőrizd, hogy nincs-e benne hízelgés (hazugság) vagy vádirat ('miért', 'bezzeg')!"

            st.session_state.trainer_messages.append({"role": "assistant", "content": coach_feedback})

    st.divider()
    for msg in reversed(st.session_state.trainer_messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
        # --- FELLEBBEZÉS / VÉDEKEZÉS A 4. FÜLÖN ---
    if len(st.session_state.trainer_messages) > 1:
        with st.expander("⚖️ Vitatod az Edző pontozását? Védd meg magad!"):
            appeal_4 = st.text_area(
                "🗣️ Miért volt jó a válaszod? (Védőbeszéd az Edzőnek):",
                placeholder="Pl.: Nem léptem bírói szerepbe, csak tényszerűen lezártam a vitát...",
                height=80,
                key="appeal_box_4"
            )
            if st.button("⚖️ Védekezés elküldése az Edzőnek", key="appeal_btn_4"):
                if appeal_4.strip():
                    last_coach = st.session_state.trainer_messages[-1]["content"]
                    st.session_state.trainer_messages.append({"role": "user", "content": f"**⚖️ VÉDŐBESZÉD:** {appeal_4}"})

                    with st.spinner("Az Edző újraszámolja a jegyeidet..."):
                        if user_api_key and GENAI_AVAILABLE:
                            client = genai.Client(api_key=user_api_key)
                            app4_prompt = f"""
                            Te a sztoikus-keresztény kommunikációs edző vagy (Rejtő Jenő humorával).
                            Az előző értékelésed ez volt:
                            {last_coach}

                            A tanuló most megvédte magát ezzel az érveléssel:
                            "{appeal_4}"

                            Értékeld a védőbeszédét! Ha jogos, amit mond, ismerd el sportszerűen (mint amikor Vanek úrnak mégis igaza lesz),
                            és adj neki KORRIGÁLT jegyeket (Őszinteség /10, Diszkréció /10, Békesség /10)!
                            """
                            try:
                                resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=app4_prompt)
                                coach_re = f"### 🏛️ Edzői Felülvizsgálat\n\n{resp.text}"
                            except Exception:
                                resp = client.models.generate_content(model="gemini-3.5-flash", contents=app4_prompt)
                                coach_re = f"### 🏛️ Edzői Felülvizsgálat\n\n{resp.text}"
                        else:
                            coach_re = "🏛️ **Edzői Felülvizsgálat:** Jogos a felvetés, a jegyeidet felfelé korrigáltuk!"

                    st.session_state.trainer_messages.append({"role": "assistant", "content": coach_re})
                    st.rerun()

# === 5. FÜL: HIVATALOS KIKÖTŐI DIPLOMA & ERŐSSÉG-GYENGESÉG MÉRLEG ===
with tab_diploma:
    st.header("📜 Hivatalos Kikötői Erkölcsi & Sztoikus Diploma")
    st.write("A Kikötői Erkölcsbíróság összegzi az eddigi elemzéseidet és edzéseidet, majd kiállítja a személyre szabott bizonyítványodat: **miben vagy osztályelső, és miben buksz meg**!")

    dip_name = st.text_input("✍️ Kinek a nevére állítsuk ki a diplomát?", value="Vanek Úr (Főkönyvelő & Igazmondó)", key="dip_student_name")

    if st.button("🎓 Diploma Kiállítása & Személyiség-Mérleg Generálása", key="gen_dip_btn", type="primary"):
        # Összegyűjtjük az eddigi beszélgetések szövegét
        history_texts = [m["content"] for m in st.session_state.get("hypo_messages", []) if m["role"] == "user"]
        trainer_texts = [m["content"] for m in st.session_state.get("trainer_messages", []) if m["role"] == "user"]
        all_user_context = "\n".join(history_texts + trainer_texts)

        if not all_user_context.strip():
            all_user_context = "A felhasználó egyenes, őszinte volt pénzügyi vezető, aki utálja a képmutatást, néha túl nyersen kimondja az igazat, de tanulja a sztoikus és keresztény diszkréciót."

        with st.spinner("A Dékanátus (Piszkos Fred és Vanek úr) aláírja a diplomádat..."):
            if user_api_key and GENAI_AVAILABLE:
                client = genai.Client(api_key=user_api_key)
                dip_prompt = f"""
                Te a Kikötői Erkölcsi Akadémia dékánja vagy (Rejtő Jenő finom humorával és keresztény-sztoikus értékrenddel).
                Elemezd a felhasználó eddigi szituációit és reakcióit:
                {all_user_context}

                Adj vissza KIZÁRÓLAG egy érvényes JSON objektumot az alábbi kulcsokkal:
                - "erosseg_cim": "Miben vagy zseniális (pl. Radikális Őszinteség & Képmutatás-Radar: 10/10)"
                - "erosseg_leiras": "2 mondatos, elismerő, humoros indoklás"
                - "bukas_cim": "Miben buksz meg / pótvizsgázol (pl. Diplomáciai Kenőanyag & Kegyes Hallgatás: 2/10)"
                - "bukas_leiras": "2 mondatos, önironikus, Rejtő-stílusú tanács, min érdemes még csiszolni"
                - "vegso_minosites": "Pl. Summa Cum Laude Igazmondó & Sztoikus Gyakornok"
                - "atlag": "8.4 / 10"
                """
                try:
                    resp = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=dip_prompt,
                        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.7)
                    )
                    dip_data = json.loads(resp.text)
                except Exception:
                    dip_data = {
                        "erosseg_cim": "💎 Radikális Őszinteség & Képmutatás-Radar (10/10)",
                        "erosseg_leiras": "Sebészi pontossággal szúrod ki a farizeusi színjátékot és a kettős mércét, és sosem hazudsz magadnak.",
                        "bukas_cim": "🕊️ Kegyes Hallgatás & Diplomáciai Fék (3/10)",
                        "bukas_leiras": "Ha igazságtalanságot vagy asztal alatti bökdösést látsz, azonnal rántod a leplet – még akkor is, ha utána két napig fagyos a hangulat a konyhában.",
                        "vegso_minosites": "Cum Laude Igazmondó & Sztoikus Gyakornok",
                        "atlag": "8.2 / 10"
                    }
            else:
                dip_data = {
                    "erosseg_cim": "💎 Radikális Őszinteség & Képmutatás-Radar (10/10)",
                    "erosseg_leiras": "Sebészi pontossággal szúrod ki a farizeusi színjátékot és a kettős mércét, és sosem hazudsz magadnak.",
                    "bukas_cim": "🕊️ Kegyes Hallgatás & Diplomáciai Fék (3/10)",
                    "bukas_leiras": "Ha igazságtalanságot vagy asztal alatti bökdösést látsz, azonnal rántod a leplet – még akkor is, ha utána két napig fagyos a hangulat a konyhában.",
                    "vegso_minosites": "Cum Laude Igazmondó & Sztoikus Gyakornok",
                    "atlag": "8.2 / 10"
                }

        dip_html = f"""
        <div style="
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            border: 4px solid #f59e0b;


            border: 4px solid #f59e0b;
            border-radius: 16px;
            padding: 36px;
            color: #f8fafc;
            text-align: center;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            box-shadow: 0 12px 30px rgba(0,0,0,0.45);
            margin: 15px 0;
        ">
            <div style="color: #fbbf24; font-size: 13px; letter-spacing: 3px; text-transform: uppercase; font-weight: bold;">
                ⚓ Kikötői Erkölcsbíróság & Sztoikus Akadémia
            </div>
            <h1 style="color: #ffffff; font-size: 32px; margin: 10px 0;">
                HIVATALOS ERKÖLCSI DIPLOMA
            </h1>
            <p style="color: #cbd5e1; font-size: 15px;">Ezúton tanúsítjuk, hogy</p>
            <div style="font-size: 30px; font-weight: bold; color: #fbbf24; border-bottom: 2px solid #f59e0b; display: inline-block; padding: 4px 28px; margin-bottom: 18px;">
                {dip_name}
            </div>
            <p style="color: #e2e8f0; font-size: 16px; margin-bottom: 22px;">
                Minősítés: <b>{dip_data['vegso_minosites']}</b> • Összesített Átlag: <b>{dip_data['atlag']}</b>
            </p>
            <div style="display: flex; gap: 16px; flex-wrap: wrap; text-align: left; margin-bottom: 20px;">
                <div style="flex: 1; min-width: 240px; background: rgba(16, 185, 129, 0.15); border: 1px solid #10b981; border-radius: 10px; padding: 16px;">
                    <div style="color: #34d399; font-weight: bold; margin-bottom: 6px;">🏆 OSZTÁLYELSŐ (ERŐSSÉGED):</div>
                    <div style="font-weight: bold; margin-bottom: 6px;">{dip_data['erosseg_cim']}</div>
                    <div style="font-size: 14px; color: #e2e8f0;">{dip_data['erosseg_leiras']}</div>
                </div>
                <div style="flex: 1; min-width: 240px; background: rgba(239, 68, 68, 0.15); border: 1px solid #ef4444; border-radius: 10px; padding: 16px;">
                    <div style="color: #f87171; font-weight: bold; margin-bottom: 6px;">💥 PÓTVIZSGA (MIBEN BUKSZ MEG):</div>
                    <div style="font-weight: bold; margin-bottom: 6px;">{dip_data['bukas_cim']}</div>
                    <div style="font-size: 14px; color: #e2e8f0;">{dip_data['bukas_leiras']}</div>
                </div>
            </div>
            <div style="color: #94a3b8; font-size: 12px; display: flex; justify-content: space-between; margin-top: 12px;">
                <span>Kiállítva: 2026. 12. 31. (Szilveszter)</span>
                <span>Ellenjegyezte: Vanek úr & Piszkos Fred</span>
            </div>
        </div>
        """

        st.markdown(dip_html, unsafe_allow_html=True)

        full_dip_download = f"<!DOCTYPE html><html lang='hu'><head><meta charset='UTF-8'><title>Diploma - {dip_name}</title></head><body style='background:#020617; padding:40px;'>{dip_html}</body></html>"
        st.download_button(
            label="📥 Diploma Letöltése (Nyomtatható / PDF-be menthető)",
            data=full_dip_download,
            file_name=f"Kikotoi_Erkolcsi_Diploma_{dip_name.replace(' ', '_')}.html",
            mime="text/html",
            type="primary"
        )
