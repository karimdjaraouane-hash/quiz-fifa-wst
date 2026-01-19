import streamlit as st
from google import genai
import time

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="WST Agent - FIFA Quiz Pro", layout="wide")

# --- STYLE PERSONNALISÉ (WST BRANDING) ---
st.markdown("""
    <style>
    .stApp { background-color: #f8f9fa; }
    .main-title { color: #1e3a8a; font-size: 32px; font-weight: bold; text-align: center; margin-bottom: 20px; }
    .module-card { background-color: white; padding: 20px; border-radius: 10px; border-left: 5px solid #1e3a8a; box-shadow: 2px 2px 10px rgba(0,0,0,0.1); }
    </style>
    """, unsafe_allow_html=True)

# --- CONNEXION À L'IA ---
try:
    client = genai.Client(api_key=st.secrets["GOOGLE_API_KEY"])
except:
    st.error("⚠️ Erreur : La clé API n'est pas configurée dans les Secrets Streamlit.")
    st.stop()

# --- INTERFACE PRINCIPALE ---
st.markdown('<div class="main-title">🏆 Formation WST Agent : Code Disciplinaire FIFA</div>', unsafe_allow_html=True)

# Barre latérale
st.sidebar.title("Configuration")
module = st.sidebar.selectbox(
    "Sélectionnez un module :",
    ["Dispositions Générales", "Infractions", "Organisation et Compétences"]
)

if st.sidebar.button("Réinitialiser le Quiz"):
    st.session_state.messages = []
    st.session_state.start_time = time.time()
    st.rerun()

# --- GESTION DU CHRONOMÈTRE ---
if "start_time" not in st.session_state:
    st.session_state.start_time = time.time()

elapsed_time = int(time.time() - st.session_state.start_time)
st.sidebar.metric("⏳ Temps écoulé", f"{elapsed_time // 60}m {elapsed_time % 60}s")

# --- LOGIQUE DU QUIZ (IA) ---
system_prompt = f"""
Tu es l'examinateur expert pour la formation WST Agent. 
Ton objectif est de préparer l'étudiant à l'examen d'agent FIFA sur le module : {module}.
Instructions :
1. Utilise le Code Disciplinaire FIFA (édition Septembre 2025).
2. Pose UNE SEULE question à choix multiple ou ouverte à la fois.
3. Après la réponse de l'étudiant, donne la correction immédiate en citant l'ARTICLE précis.
4. Ajoute un commentaire pédagogique pour aider à la mémorisation.
5. Garde un ton professionnel et encourageant (Maître Djaraouane).
"""

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": f"Bonjour ! Prêt pour votre révision sur les **{module}** ? Voici votre première question..."}
    ]

# Affichage des messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Entrée utilisateur
if prompt := st.chat_input("Votre réponse ici..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response = client.models.generate_content(
            model='gemini-1.5-flash',
            contents=prompt,
            config={'system_instruction': system_prompt}
        )
        st.markdown(response.text)
        st.session_state.messages.append({"role": "assistant", "content": response.text})
