import datetime as dt
import sys
from pathlib import Path

import streamlit as st

# Access chatbot.py and recommender.py inside notebooks
PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR / "notebooks"))

from chatbot import (
    dataset_error,
    dataset_ready,
    get_raw_recommendations,
    recommend_movie,
)
# =====================================================================
# Page config
# =====================================================================

st.set_page_config(
    page_title="Smartflix · AI Watch Recommendations",
    page_icon="≡🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =====================================================================
# Design tokens / CSS
# =====================================================================
# Palette  : bg #0A0A0E · panel #14141B · card #1B1B23 · border #2A2A35
#            accent (signature) #FF3D5C · ai accent #29E0C2
#            text #F2F2F5 · muted #8C8C97
# Type     : display "Anton" (wordmark/section labels) · body "Inter"
#            data/mono "JetBrains Mono" (match-score numerals)

st.markdown(
    """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">

<style>

/* ---------- reset Streamlit chrome ---------- */
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {
    visibility: hidden;
    height: 0;
}
header[data-testid="stHeader"] {
    background: transparent;
}
.block-container {
    padding-top: 1.2rem;
    padding-bottom: 3rem;
    max-width: 1280px;
}
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: #0A0A0E; }
::-webkit-scrollbar-thumb { background: #2A2A35; border-radius: 6px; }

/* ---------- base ---------- */
html, body, .stApp {
    background: #0A0A0E !important;
    color: #F2F2F5;
    font-family: 'Inter', sans-serif;
}
* { box-sizing: border-box; }

h1, h2, h3, h4, h5 { color: #F2F2F5; font-family: 'Inter', sans-serif; }

a { color: #29E0C2; }

/* ---------- wordmark ---------- */
.nr-wordmark {
    font-family: 'Anton', sans-serif;
    font-size: 28px;
    letter-spacing: 1px;
    color: #F2F2F5;
    line-height: 1;
    display: flex;
    align-items: center;
    gap: 8px;
}
.nr-wordmark span { color: #FF3D5C; }
.nr-tagline {
    color: #6E6E78;
    font-size: 12px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-top: 2px;
}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
    background: #0E0E13;
    border-right: 1px solid #1F1F28;
}
[data-testid="stSidebar"] > div { padding-top: 1.6rem; }

.nr-sidebar-section {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #54545E;
    margin: 22px 0 10px 0;
}

/* radio-as-nav */
[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 2px;
}
[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent;
    border-radius: 8px;
    padding: 9px 12px;
    width: 100%;
    transition: background 0.15s ease;
}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #181821;
}
[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
    display: none;
}
[data-testid="stSidebar"] div[role="radiogroup"] p {
    font-size: 14.5px;
    font-weight: 500;
    color: #C9C9D2;
}
[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] {
    background: #1B1B26;
    box-shadow: inset 3px 0 0 #FF3D5C;
}
[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] p {
    color: #F2F2F5;
    font-weight: 700;
}

.nr-history-chip {
    background: #14141C;
    border: 1px solid #20202A;
    border-radius: 8px;
    padding: 7px 10px;
    margin-bottom: 6px;
    font-size: 13px;
    color: #A9A9B3;
    display: flex;
    justify-content: space-between;
    gap: 8px;
}
.nr-history-chip b { color: #E4E4E9; font-weight: 600; }
.nr-history-time {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    color: #54545E;
    white-space: nowrap;
}
.nr-empty {
    color: #54545E;
    font-size: 12.5px;
    font-style: italic;
}

/* ---------- hero ---------- */
.nr-hero {
    padding: 6px 0 18px 0;
}
.nr-hero h1 {
    font-family: 'Anton', sans-serif;
    font-size: 38px;
    letter-spacing: 0.3px;
    margin-bottom: 4px;
}
.nr-hero h1 span { color: #FF3D5C; }
.nr-hero p {
    color: #8C8C97;
    font-size: 15px;
    max-width: 620px;
}

/* ---------- search ---------- */
.nr-search-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6E6E78;
    margin-bottom: 6px;
}
div[data-testid="stTextInput"] input {
    background: #14141C !important;
    border: 1px solid #26262F !important;
    border-radius: 12px !important;
    color: #F2F2F5 !important;
    padding: 14px 16px !important;
    font-size: 15px !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #FF3D5C !important;
    box-shadow: 0 0 0 3px rgba(255,61,92,0.15) !important;
}
div[data-testid="stTextInput"] input::placeholder { color: #54545E; }

div.stButton > button {
    background: #FF3D5C !important;
    color: #0A0A0E !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    padding: 0.7rem 1.6rem !important;
    transition: transform 0.12s ease, background 0.15s ease;
}
div.stButton > button:hover {
    background: #FF5A75 !important;
    transform: translateY(-1px);
}
div.stButton > button:active { transform: translateY(0); }

/* ---------- AI panel ---------- */
.nr-ai-panel {
    background: linear-gradient(150deg, #11151A 0%, #14191C 100%);
    border: 1px solid #1E2A29;
    border-radius: 16px;
    padding: 22px 24px;
    margin: 18px 0 26px 0;
    position: relative;
    overflow: hidden;
}
.nr-ai-panel::before {
    content: "";
    position: absolute;
    top: -40%; right: -10%;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(41,224,194,0.18) 0%, transparent 70%);
}
.nr-ai-label {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #29E0C2;
    background: rgba(41,224,194,0.10);
    border: 1px solid rgba(41,224,194,0.28);
    border-radius: 20px;
    padding: 4px 12px;
    margin-bottom: 12px;
}
.nr-ai-dot {
    width: 6px; height: 6px; border-radius: 50%;
    background: #29E0C2;
    box-shadow: 0 0 8px #29E0C2;
}
.nr-ai-body {
    color: #D6D6DD;
    font-size: 14.5px;
    line-height: 1.65;
    white-space: pre-wrap;
    position: relative;
    z-index: 1;
}

/* ---------- section header ---------- */
.nr-section-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin: 8px 0 16px 0;
    border-bottom: 1px solid #1C1C25;
    padding-bottom: 10px;
}
.nr-section-head h3 {
    font-size: 18px;
    font-weight: 700;
    margin: 0;
}
.nr-section-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    color: #54545E;
}

/* ---------- movie cards ---------- */
.nr-card {
    background: #15151D;
    border: 1px solid #232330;
    border-radius: 14px;
    padding: 16px 16px 14px 16px;
    height: 100%;
    min-height: 270px;
    display: flex;
    flex-direction: column;
    transition: border-color 0.15s ease, transform 0.15s ease;
}
.nr-card:hover {
    border-color: #3A3A48;
    transform: translateY(-2px);
}
.nr-card-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 10px;
    margin-bottom: 10px;
}
.nr-card-title {
    font-size: 15.5px;
    font-weight: 700;
    color: #F2F2F5;
    line-height: 1.3;
}
.nr-match {
    flex-shrink: 0;
    width: 42px;
    height: 42px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #29E0C2;
    background:
        radial-gradient(closest-side, #15151D 67%, transparent 68% 100%),
        conic-gradient(#29E0C2 calc(var(--m) * 1%), #232330 0);
}
.nr-genres {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 10px;
}
.nr-badge {
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    color: #FF8FA1;
    background: rgba(255,61,92,0.10);
    border: 1px solid rgba(255,61,92,0.25);
    border-radius: 20px;
    padding: 3px 9px;
}
.nr-desc {
    color: #9A9AA4;
    font-size: 12.8px;
    line-height: 1.55;
    flex-grow: 1;
}

/* ---------- empty / status states ---------- */
.nr-status {
    border: 1px dashed #2A2A35;
    border-radius: 14px;
    padding: 28px;
    text-align: center;
    color: #6E6E78;
    font-size: 14px;
}

/* ---------- responsive ---------- */
@media (max-width: 768px) {
    .nr-hero h1 { font-size: 28px; }
    .nr-card { min-height: 230px; }
}

</style>
""",
    unsafe_allow_html=True,
)

# =====================================================================
# Session state
# =====================================================================

if "History" not in st.session_state:
    st.session_state.History = []  # list of dicts: {title, time}
if "nav" not in st.session_state:
    st.session_state.nav = "Discover"
if "last_query" not in st.session_state:
    st.session_state.last_query = ""

# =====================================================================
# Sidebar
# =====================================================================

with st.sidebar:
    st.markdown(
        """
        <div class="nr-wordmark">≡🎬 Smartflix</div>
        <div class="nr-tagline">Smart watch recommendations</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='nr-sidebar-section'>Navigate</div>", unsafe_allow_html=True)
    st.session_state.nav = st.radio(
        "nav",
        ["Discover", "History", "About"],
        label_visibility="collapsed",
        index=["Discover", "History", "About"].index(st.session_state.nav),
    )

    st.markdown("<div class='nr-sidebar-section'>Recent searches</div>", unsafe_allow_html=True)
    if st.session_state.History:
        for item in reversed(st.session_state.History[-6:]):
            st.markdown(
                f"""<div class="nr-history-chip">
                        <b>≡🎬 {item['title']}</b>
                        <span class="nr-history-time">{item['time']}</span>
                    </div>""",
                unsafe_allow_html=True,
            )
    else:
        st.markdown("<div class='nr-empty'>No searches yet - try something below.</div>", unsafe_allow_html=True)

    st.markdown("<div class='nr-sidebar-section'>Stack</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='nr-empty'>Streamlit · scikit-learn (TF-IDF + cosine similarity) · Gemini 2.5 Flash</div>",
        unsafe_allow_html=True,
    )

# =====================================================================
# Hero + search (Discover)
# =====================================================================

def render_card(row):
    genres = [g.strip() for g in str(row["listed_in"]).split(",") if g.strip()][:3]
    badges = "".join(f"<span class='nr-badge'>{g}</span>" for g in genres)
    desc = str(row["description"])
    desc = desc[:150].rsplit(" ", 1)[0] + "..." if len(desc) > 150 else desc
    match = int(row.get("match", 0))

    st.markdown(
        f"""
        <div class="nr-card">
            <div class="nr-card-top">
                <div class="nr-card-title">{row['title']}</div>
                <div class="nr-match" style="--m:{match};">{match}%</div>
            </div>
            <div class="nr-genres">{badges}</div>
            <div class="nr-desc">{desc}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if st.session_state.nav == "Discover":

    st.markdown(
        """
        <div class="nr-hero">
            <h1>Find your next <span>watch</span>.</h1>
            <p>"Tell us a movie you loved and Smartflix AI will find similar titles using AI-powered recommendations."
            
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not dataset_ready():
        st.markdown(
            f"<div class='nr-status'>ΓÜá∩╕Å Catalog unavailable: {dataset_error()}<br>"
            f"Add the dataset at <code>data/Netflix_titles.csv</code> to enable search.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown("<div class='nr-search-label'>Search the catalog</div>", unsafe_allow_html=True)
        col_in, col_btn = st.columns([5, 1])
        with col_in:
            movie = st.text_input(
                "search",
                placeholder="e.g. Stranger Things, Inception, The Crown...",
                label_visibility="collapsed",
            )
        with col_btn:
            go = st.button("Recommend", use_container_width=True)

        if go:
            if not movie.strip():
                st.warning("Enter a title to get recommendations.")
            else:
                recs = get_raw_recommendations(movie, n=10)
                if recs is None:
                    st.markdown(
                        "<div class='nr-status'>No match found in the catalog. Try a different title.</div>",
                        unsafe_allow_html=True,
                    )
                else:
                    st.session_state.History.append(
                        {"title": movie.strip(), "time": dt.datetime.now().strftime("%H:%M")}
                    )
                    st.session_state.last_query = movie.strip()

                    top5 = recs.head(5)

                    st.markdown(
                        """
                        <div class="nr-ai-panel">
                            <div class="nr-ai-label"><span class="nr-ai-dot"></span> AI Recommendations</div>
                        """,
                        unsafe_allow_html=True,
                    )
                    with st.spinner("Thinking through the shortlist..."):
                        ai_text = recommend_movie(movie, top5)
                    st.markdown(f"<div class='nr-ai-body'>{ai_text}</div></div>", unsafe_allow_html=True)

                    st.markdown(
                        f"""
                        <div class="nr-section-head">
                            <h3>Matched titles</h3>
                            <span class="nr-section-sub">RANKED BY CONTENT SIMILARITY</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    cols = st.columns(5)
                    for col, (_, row) in zip(cols, top5.iterrows()):
                        with col:
                            render_card(row)

        elif st.session_state.last_query:
            st.markdown(
                f"<div class='nr-status'>Showing results for the last search will appear here. "
                f'Search again to refresh "{st.session_state.last_query}".</div>',
                unsafe_allow_html=True,
            )

# =====================================================================
# History page
# =====================================================================

elif st.session_state.nav == "History":
    st.markdown(
        """
        <div class="nr-hero">
            <h1>Search <span>history</span>.</h1>
            <p>Everything you've looked up this session, most recent first.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.History:
        st.markdown("<div class='nr-status'>No searches yet. Head to Discover to get started.</div>", unsafe_allow_html=True)
    else:
        for item in reversed(st.session_state.History):
            st.markdown(
                f"""<div class="nr-history-chip" style="font-size:14px; padding:12px 14px;">
                        <b>≡🎬 {item['title']}</b>
                        <span class="nr-history-time">{item['time']}</span>
                    </div>""",
                unsafe_allow_html=True,
            )

# =====================================================================
# About page
# =====================================================================

else:
    st.markdown(
        """
        <div class="nr-hero">
            <h1>About <span>Smartflix</span>.</h1>
            <p>A small, portfolio-grade recommendation product.</p>
        </div>
        <div class="nr-card" style="min-height:auto;">
            <p class="nr-desc" style="font-size:14px;">
                Smartflix pairs a TF-IDF + cosine-similarity content engine over a titles
                catalog with a Gemini-powered co-pilot that explains <em>why</em> each pick
                fits. The match score on every card is the engine's real similarity score -
                not a placeholder.
            </p>
            <br>
            <p class="nr-desc" style="font-size:14px;">
                Built with Streamlit, scikit-learn, and Google's Gemini API.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
