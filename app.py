import streamlit as st
import pdfplumber
import json
import re
import time

from streamlit_lottie import st_lottie

# ================== PAGE CONFIG ==================
st.set_page_config(
    page_title="AdaptIQ",
    page_icon="🚀",
    layout="wide"
)

# ================== CSS ==================
st.markdown("""
<style>

.loading-overlay {
    position: fixed;
    top: 0; left: 0;
    width: 100vw;
    height: 100vh;
    background: rgba(0,0,0,0.55);
    z-index: 9999;
    display: flex;
    align-items: center;
    justify-content: center;
}

.app-title {
    font-size: 2.4rem;
    font-weight: 800;
}

.footer {
    text-align:center;
    font-size:0.8rem;
    color:gray;
    margin-top:60px;
}

div.stButton > button {
    height:3.2em;
    padding:0 2.6em;
    border-radius:999px;
    font-weight:600;
}

</style>
""", unsafe_allow_html=True)

# ================== SESSION ==================
if "phase" not in st.session_state:
    st.session_state.phase = "idle"

# ================== LOTTIE ==================
def load_lottie(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

LOADING = load_lottie("assets/animations/loading.json")
SUCCESS = load_lottie("assets/animations/success.json")
AI_BALL = load_lottie("assets/animations/fun.json")

# ================== HELPERS ==================
def extract_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for p in pdf.pages:
            text += p.extract_text() or ""
    return text.lower()

def tokenize(text):
    return set(re.findall(r"[a-zA-Z+#.]+", text))

ACTION_VERBS = {"developed","built","designed","implemented","optimized","led","created","improved"}

SKILLS = {
    "Languages": {"python","sql","java","c++"},
    "Tools": {"excel","tableau","power","sas"},
    "Concepts": {"analysis","statistics","visualization"}
}

def analyze(resume_text, jd_text):
    resume_words = tokenize(resume_text)
    jd_words = tokenize(jd_text)

    jd_keywords = {w for w in jd_words if len(w) > 2}
    matched = jd_keywords & resume_words

    score = int((len(matched) / len(jd_keywords)) * 100) if jd_keywords else 0

    # Skill gaps
    missing = {}
    for cat, vals in SKILLS.items():
        miss = vals - resume_words
        if miss:
            missing[cat] = miss

    # Resume quality checks
    quality_issues = []

    if len(resume_text.split()) < 350:
        quality_issues.append("Resume content is too brief for ATS depth")

    if not resume_words & ACTION_VERBS:
        quality_issues.append("Lack of strong action verbs in experience")

    if not re.search(r"\d+%", resume_text):
        quality_issues.append("No measurable impact (percentages, metrics)")

    if "experience" not in resume_text and "project" not in resume_text:
        quality_issues.append("Experience or Projects section missing")

    return score, missing, quality_issues

# ================== HEADER ==================
st.markdown('<div class="app-title">🚀 AdaptIQ</div>', unsafe_allow_html=True)
st.divider()

# ================== IDLE ==================
if st.session_state.phase == "idle":

    resume = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    jd = st.text_area("Paste Job Description", height=180)

    if st.button("🚀 Launch AI Analysis"):
        if resume and jd.strip():
            st.session_state.resume_text = extract_text(resume)
            st.session_state.jd_text = jd.lower()
            st.session_state.phase = "loading"
            st.rerun()
        else:
            st.warning("Please upload both resume and job description.")

# ================== LOADING ==================
elif st.session_state.phase == "loading":

    st.markdown('<div class="loading-overlay">', unsafe_allow_html=True)
    st_lottie(LOADING, height=260)
    st.markdown('</div>', unsafe_allow_html=True)

    time.sleep(1.5)

    score, gaps, quality = analyze(
        st.session_state.resume_text,
        st.session_state.jd_text
    )

    st.session_state.score = score
    st.session_state.gaps = gaps
    st.session_state.quality = quality

    st.session_state.phase = "success" if score >= 90 else "analysis"
    st.rerun()

# ================== SUCCESS ==================
elif st.session_state.phase == "success":
    st_lottie(SUCCESS, height=340)
    time.sleep(1)
    st.session_state.phase = "analysis"
    st.rerun()

# ================== ANALYSIS ==================
elif st.session_state.phase == "analysis":

    st_lottie(AI_BALL, height=160)

    st.markdown(f"## 📊 ATS Score: **{st.session_state.score}%**")
    st.progress(st.session_state.score / 100)

    st.markdown("### 🔍 Skill & Resume Evaluation")

    if st.session_state.gaps:
        for k, v in st.session_state.gaps.items():
            st.markdown(f"**Missing {k}:** {', '.join(v)}")
    else:
        st.info("Technical skills largely match the job requirements.")

    if st.session_state.quality:
        st.markdown("**Resume Improvement Areas:**")
        for q in st.session_state.quality:
            st.markdown(f"- {q}")
    else:
        st.success("Resume structure and presentation are strong.")

    if st.button("🔁 New Analysis"):
        st.session_state.phase = "idle"
        st.rerun()

# ================== FOOTER ==================
st.markdown('<div class="footer">AdaptIQ • Resume Evaluation System</div>', unsafe_allow_html=True)



