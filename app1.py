import streamlit as st
import base64
from menu_page import show_menu_page
from cart_page import show_cart_page
from admin_page import show_admin_page
from service_page import show_service_page

# ปรับกลับมาเป็น centered เพื่อให้คุม Container ในมือถือง่ายขึ้น
st.set_page_config(layout="centered", page_title="Midwinter Menu")

def get_base64(file_path):
    try:
        with open(file_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except: return ""

img_b64 = get_base64("MWT1.jpg")

# --- CSS ชุด "บังคับมือถือ" (Ultimate Mobile Fix) ---
st.markdown(f"""
    <style>
    /* 1. พื้นหลังมืดลงเพื่อให้ตัวหนังสือขาวเด่น */
    .stApp {{
        background-image: url("data:image/jpg;base64,{img_b64}");
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
    }}
    .stApp::before {{
        content: "";
        position: fixed;
        top: 0; left: 0; width: 100%; height: 100%;
        background-color: rgba(0, 0, 0, 0.65); 
        z-index: -1;
    }}

    /* 2. จัดการโครงสร้างเฉพาะมือถือ (หน้าจอเล็กกว่า 768px) */
    @media only screen and (max-width: 768px) {{
        /* บังคับคอลัมน์ซ้อนกัน */
        [data-testid="column"], [data-testid="stHorizontalBlock"] {{
            width: 100% !important;
            flex: none !important;
            display: block !important;
            margin-bottom: 20px !important;
        }}
        
        /* ปรับรูปภาพอาหารให้พอดีจอ */
        [data-testid="stImage"] img {{
            border-radius: 15px !important;
            width: 100% !important;
            height: auto !important;
        }}

        /* ปุ่มตะกร้า/เสร็จสิ้น ยกเลิกการลอยค้างในมือถือ */
        .stButton > button[kind="primary"] {{
            position: relative !important;
            bottom: 0 !important;
            right: 0 !important;
            width: 100% !important;
            height: 55px !important;
            font-size: 1.2rem !important;
            margin-top: 10px !important;
        }}
        
        /* ปรับระยะห่างขอบจอไม่ให้ตัวหนังสือติดขอบ */
        .main .block-container {{
            padding: 10px 15px !important;
        }}
    }}

    /* 3. ฟอนต์ขาวและเงาตัวอักษร (ยกเว้นช่อง Input) */
    [data-testid="stMain"] .stMarkdown p, 
    [data-testid="stMain"] h1, [data-testid="stMain"] h2, 
    [data-testid="stMain"] h3, [data-testid="stMain"] span,
    [data-testid="stMain"] label {{
        color: white !important;
        text-shadow: 2px 2px 4px #000 !important;
    }}

    /* 4. ช่อง Input ต้องอ่านออก */
    input, [data-testid="stNumberInput"] input {{
        color: black !important;
        background-color: white !important;
    }}
    </style>
""", unsafe_allow_html=True)

# --- Session State & Logic ---
if 'page' not in st.session_state: st.session_state.page = "Menu"
if 'cart' not in st.session_state: st.session_state.cart = {}
if 'language' not in st.session_state: st.session_state.language = "th"

CATEGORIES = ["อาหาร/Food", "เครื่องดื่ม/Drink", "ขนมหวาน/Dessrets", "พิซซ่า/Pizza"]

with st.sidebar:
    if img_b64: st.image("MWT1.jpg", width=150)
    if st.button("🌐 TH / EN"):
        st.session_state.language = "en" if st.session_state.language == "th" else "th"
        st.rerun()
    st.divider()
    u = st.text_input("User")
    p = st.text_input("Pass", type="password")
    if st.button("Login"):
        if u == "service" and p == "service123": st.session_state.page = "Service"
        st.rerun()
    if st.button("🏠 Main Menu"): 
        st.session_state.page = "Menu"
        st.rerun()

def set_page(p):
    st.session_state.page = p
    st.rerun()

if st.session_state.page == "Service": 
    show_service_page()
elif st.session_state.page == "Cart": 
    show_cart_page(set_page)
else: 
    show_menu_page(CATEGORIES, set_page)