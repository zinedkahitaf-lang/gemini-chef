import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="Gemini Şef - Akıllı Mutfak Dostu",
    page_icon="👨‍🍳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for Premium Look
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
        color: #ffffff;
    }
    .stButton > button {
        background: linear-gradient(45deg, #FF4B2B, #FF416C);
        color: white;
        border: none;
        border-radius: 20px;
        padding: 10px 25px;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 15px rgba(255, 75, 43, 0.4);
    }
    .chat-message {
        padding: 1.5rem; border-radius: 15px; margin-bottom: 1rem; display: flex
    }
    .chat-message.user {
        background-color: #2b313e
    }
    .chat-message.bot {
        background-color: #475063
    }
    .chat-message .avatar {
      width: 20%;
    }
    .chat-message .avatar img {
      max-width: 78px;
      max-height: 78px;
      border-radius: 50%;
      object-fit: cover;
    }
    .chat-message .message {
      width: 80%;
      padding: 0 1.5rem;
      color: #fff;
    }
    </style>
    """, unsafe_allow_html=True)

# Sidebar for Setup
with st.sidebar:
    st.title("👨‍🍳 Gemini Şef")
    st.markdown("---")
    
    # API Key Input with Session State
    # Önce Streamlit Cloud secrets'tan kontrol et
    if "api_key" not in st.session_state:
        try:
            st.session_state.api_key = st.secrets["GEMINI_API_KEY"]
        except (KeyError, FileNotFoundError):
            st.session_state.api_key = ""
        
    api_key_input = st.text_input(
        "Gemini API Key:", 
        value=st.session_state.api_key,
        type="default",
        help="Google API Key'inizi buraya yapıştırın.",
        placeholder="AIzaSy..."
    )
    
    if st.button("Anahtarı Kaydet"):
        st.session_state.api_key = api_key_input
        if api_key_input:
            genai.configure(api_key=api_key_input)
            st.success("API Anahtarı başarıyla kuruldu! ✅")
        else:
            st.error("Lütfen geçerli bir anahtar girin!")

    st.markdown("---")
    st.info("💡 **Hala yapıştıramıyor musun?** \nKlavye kısayolu (CTRL+V) kullanmayı veya sağ tık -> Yapıştır demeyi dene.")
    
    st.markdown("---")
    st.info("Bu uygulama, elinizdeki malzemelere göre size en iyi yemek tariflerini önerir ve sizinle mutfak hakkında sohbet eder.")

# Global API Configuration
if st.session_state.api_key:
    genai.configure(api_key=st.session_state.api_key)
    api_key = st.session_state.api_key
else:
    api_key = None

# Main Header
st.title("🌟 AI Mutfak Asistanı")
st.subheader("Malzemelerinizi söyleyin, size harikalar yaratalım!")

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Function to generate AI response
def get_ai_response(prompt, context_messages):
    try:
        # System Instruction
        system_instruction = (
            "Sen profesyonel ve arkadaş canlısı bir Türk şefisin. "
            "Kullanıcı sana 1 ile 10 arasında malzeme verebilir. "
            "Görevin: \n"
            "1. Kullanıcının malzemelerini anla.\n"
            "2. Bu malzemelerle yapılabilecek lezzetli ve pratik tarifler öner.\n"
            "3. Eksik olan ama tadı güzelleştirecek 1-2 yan malzeme önerebilirsin.\n"
            "4. Kullanıcıyla samimi bir dille sohbet et, mutfak ipuçları ver.\n"
            "5. Eğer kullanıcı saçma veya mutfak dışı bir şey söylerse, kibarca konuyu yemeğe geri getir."
        )
        
        # Initialize model with system instruction
        # Using variants to find a working model
        model_names = ['gemini-2.0-flash', 'gemini-2.5-flash', 'gemini-2.0-flash-lite']
        
        last_error = ""
        for model_name in model_names:
            try:
                model = genai.GenerativeModel(
                    model_name=model_name,
                    system_instruction=system_instruction
                )
                
                # Start a chat session
                chat = model.start_chat(history=[])
                
                # Send the prompt
                response = chat.send_message(prompt)
                return response.text
            except Exception as e:
                last_error = str(e)
                continue # Try next model
        
        return f"Üzgünüm, bir hata oluştu: {last_error}\n\nLütfen API anahtarınızın güncel olduğundan ve modellerin (Gemini 1.5 Flash veya Gemini Pro) kullanımına açık olduğundan emin olun."
    except Exception as e:
        return f"Sistem hatası: {str(e)}"

# User Input
if prompt := st.chat_input("Hangi malzemelerin var? (Örn: Domates, Biber, Patlıcan...)"):
    if not st.session_state.api_key:
        st.error("Lütfen önce sol menüden API anahtarınızı girip 'Anahtarı Kaydet' butonuna basın!")
    else:
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate bot response
        with st.chat_message("assistant"):
            with st.spinner("Şef düşünülüyor..."):
                response = get_ai_response(prompt, st.session_state.messages[:-1])
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})

# Visual Asset (Initial state)
if not st.session_state.messages:
    st.info("👋 Merhaba! Ben Gemini Şef. Bana elindeki malzemeleri söyle, sana ne pişirebileceğini söyleyeyim!")
    # Placeholder for a beautiful AI generated image
    # Note: In a real app, we would use the image generator tool but here we just show a banner
    st.image("https://images.unsplash.com/photo-1556910103-1c02745aae4d?ixlib=rb-1.2.1&auto=format&fit=crop&w=1350&q=80", caption="Mutfakta Sihir Başlasın!")
