import streamlit as st
import base64
from database import load_menu_data_from_db
from translations import T

def get_base64_image(file_path):
    try:
        with open(file_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except: return ""

def update_cart(row_id, row_name, row_price):
    new_qty = st.session_state[f"m_{row_id}"]
    if new_qty > 0:
        st.session_state.cart[row_id] = {'name': row_name, 'price': row_price, 'quantity': new_qty}
    elif row_id in st.session_state.cart:
        st.session_state.cart.pop(row_id)

def show_menu_page(CATEGORIES, set_page):
    # เตรียมรูปพื้นหลังสำหรับเวอร์ชันคอมพิวเตอร์เท่านั้น
    bg_list = [get_base64_image(f"MWTbg{i}.jpg") for i in range(1, 6)]

    # --- CSS: แยกดีไซน์คอมและมือถือออกจากกัน ---
    st.markdown("""
        <style>
        /* 1. สไตล์หน้าจอมือถือ (Mobile) */
        @media (max-width: 768px) {
            .desktop-only { display: none !important; }
            .mobile-card {
                position: relative; width: 100%; height: 250px;
                border-radius: 20px; overflow: hidden; margin-bottom: 10px;
                border: 1px solid rgba(255,255,255,0.2);
            }
            .mobile-img { width: 100%; height: 100%; object-fit: cover; }
            .mobile-overlay {
                position: absolute; bottom: 0; left: 0; right: 0; height: 100%;
                background: linear-gradient(to top, rgba(0,0,0,1) 0%, rgba(0,0,0,0.2) 60%, transparent 100%);
                display: flex; flex-direction: column; justify-content: flex-end; padding: 20px;
            }
        }

        /* 2. สไตล์หน้าจอคอมพิวเตอร์ (Desktop - แบบเดิมที่มีพื้นหลังการ์ด) */
        @media (min-width: 769px) {
            .mobile-only { display: none !important; }
            .desktop-card-bg {
                background-size: cover; background-position: center; border-radius: 20px;
                padding: 20px; margin-bottom: -180px; height: 200px; 
                border: 1px solid rgba(255,255,255,0.2); box-shadow: 0 12px 24px rgba(0,0,0,0.6);
            }
        }

        /* ส่วนหัวข้อ */
        .menu-header { text-align: center; font-size: 3rem; font-weight: 800; color: white; text-shadow: 2px 2px 10px #000; margin-bottom: 20px; }
        
        /* แก้ไข Number Input ให้พื้นขาวตัวดำ */
        div[data-testid="stNumberInput"] input { color: black !important; background-color: white !important; font-weight: bold !important; }
        </style>
    """, unsafe_allow_html=True)

    st.markdown('<h1 class="menu-header">🍽️ MIDWINTER MENU</h1>', unsafe_allow_html=True)

    # ปุ่มตะกร้าลอย
    total_items = sum(v['quantity'] for v in st.session_state.cart.values())
    total_price = sum(v['price'] * v['quantity'] for v in st.session_state.cart.values())
    if total_items > 0:
        if st.button(f"🛒 {total_items} | {total_price:,.0f} ฿", type="primary"):
            set_page("Cart")

    df = load_menu_data_from_db()
    cat = st.radio("Cat", CATEGORIES, horizontal=True, label_visibility="collapsed")
    items = df[df['category'] == cat]

    for index, (idx_row, row) in enumerate(items.iterrows()):
        th, en = row['name'].split("/", 1) if "/" in row['name'] else (row['name'], "")
        name_main = th.strip() if st.session_state.language == "th" else en.strip()
        name_sub = en.strip() if st.session_state.language == "th" else th.strip()

        # --- [แบบมือถือ] ตัวหนังสือซ้อนบนภาพ ---
        st.markdown(f"""
            <div class="mobile-only">
                <div class="mobile-card">
                    <img src="{row['image_url']}" class="mobile-img">
                    <div class="mobile-overlay">
                        <h2 style="margin:0; color:white;">{name_main}</h2>
                        <p style="margin:0; color:#FFD700; font-size:0.9rem;">{name_sub}</p>
                        <h2 style="margin:0; color:#00FF00;">{row['price']} ฿</h2>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        # --- [แบบคอมพิวเตอร์] การ์ดแบบเดิมที่มีภาพพื้นหลังการ์ดสลับสี ---
        bg_img_b64 = bg_list[index % 5]
        st.markdown(f"""
            <div class="desktop-only">
                <div class="desktop-card-bg" style="background-image: linear-gradient(rgba(0,0,0,0.6), rgba(0,0,0,0.6)), url('data:image/jpg;base64,{bg_img_b64}');">
                </div>
                <div style="display: flex; align-items: center; padding: 20px; gap: 20px; position: relative; z-index: 10;">
                    <img src="{row['image_url']}" style="width:160px; height:160px; border-radius:15px; border:2px solid white; object-fit:cover;">
                    <div style="flex-grow: 1;">
                        <h2 style="margin:0;">{name_main}</h2>
                        <p style="opacity:0.8; margin:0;">{name_sub}</p>
                        <h2 style="color:#00FF00; margin-top:10px;">{row['price']} ฿</h2>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        # --- ส่วนเลือกจำนวน (ใช้ร่วมกันทั้ง 2 ระบบ) ---
        default_qty = st.session_state.cart.get(row['id'], {}).get('quantity', 0)
        c1, c2 = st.columns([1, 2])
        with c1:
            st.number_input("", 0, 20, value=default_qty, key=f"m_{row['id']}", 
                            on_change=update_cart, args=(row['id'], row['name'], row['price']), label_visibility="collapsed")
        
        st.write("") # เพิ่มระยะห่างระหว่างเมนู