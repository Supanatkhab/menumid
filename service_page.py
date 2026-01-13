import streamlit as st
import pandas as pd
import json
from database import load_active_orders, update_order_status, delete_order_from_db
from streamlit_autorefresh import st_autorefresh
from datetime import timedelta

def show_service_page():
    st_autorefresh(interval=3000, key="service_refresh_key")
    
    # --- ปรับแต่ง CSS: ลบคุณสมบัติลอยตัวออก และเน้นกรอบดำ ---
    st.markdown("""
        <style>
        /* 1. ยกเลิกการลอยของปุ่ม Primary ในหน้านี้ */
        [data-testid="stMain"] .stButton > button {
            position: static !important;
            width: 100% !important;
            margin-top: 10px !important;
            border-radius: 10px !important;
            box-shadow: none !important;
        }

        /* 2. กรอบดำคลุมออเดอร์ */
        .order-card-service {
            background-color: rgba(0, 0, 0, 0.85) !important;
            border: 1px solid rgba(255, 255, 255, 0.2) !important;
            padding: 20px !important;
            border-radius: 15px !important;
            margin-bottom: 20px !important;
        }
        
        .order-card-service h3, .order-card-service p, .order-card-service li {
            color: white !important;
        }
        
        .item-name-service {
            color: #FFD700 !important; /* ชื่อไทยสีทอง */
            font-weight: bold;
        }

        .customer-name {
            color: #00FF00 !important; /* ชื่อลูกค้าสีเขียวสว่างให้เห็นชัด */
            font-size: 1.1rem;
            font-weight: bold;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<h1 style='text-align: center; color: white;'>Servicer / บริการ</h1>", unsafe_allow_html=True)
    st.divider()

    orders = load_active_orders()
    if not orders:
        st.info("ไม่มีรายการออเดอร์ใหม่")
        return

    df_orders = pd.DataFrame(orders)
    col_new, col_in_service = st.columns(2)
    
    def format_item_name(full_name):
        if "/" in full_name:
            th, en = full_name.split("/", 1)
            return f"<span class='item-name-service'>{th.strip()}</span><br><span style='font-size:0.8rem; color:#BBB;'>{en.strip()}</span>"
        return f"<span class='item-name-service'>{full_name}</span>"

    for status, col, title, btn_txt, next_status in [
        ('New Order', col_new, "🔔 ออเดอร์ใหม่", "▶️ รับออเดอร์", 'In Service'),
        ('In Service', col_in_service, "⏳ กำลังบริการ", "✅ เสร็จสิ้น", 'Delete')
    ]:
        with col:
            st.markdown(f"<h2 style='text-align:center; color:white;'>{title}</h2>", unsafe_allow_html=True)
            filtered = df_orders[df_orders['status'] == status]
            
            for _, order in filtered.iterrows():
                # เวลาไทย UTC+7
                time_th = pd.to_datetime(order['created_at']) + timedelta(hours=7)
                items_json = json.loads(order['items'])
                
                # ดึงชื่อลูกค้า (ถ้าไม่มีให้แสดงว่า ไม่ระบุชื่อ)
                cust_name = order.get('customer_name', 'ไม่ระบุชื่อ')
                
                items_list_html = "".join([f"<li>• {format_item_name(item['name'])} (x{item['quantity']})</li>" for item in items_json])

                # --- ส่วนของข้อมูลออเดอร์ในกรอบดำ (เพิ่มชื่อลูกค้าตรงนี้) ---
                st.markdown(f"""
                    <div class="order-card-service">
                        <h3 style="margin:0;">โต๊ะ: {order['table_number']}</h3>
                        <p class="customer-name">👤 คุณ: {cust_name}</p>
                        <p style="font-size:0.85rem; opacity:0.7;">เวลา: {time_th.strftime('%H:%M:%S')}</p>
                        <hr style="border:0.5px solid rgba(255,255,255,0.1);">
                        <ul style="list-style:none; padding:0; margin:0;">
                            {items_list_html}
                        </ul>
                    </div>
                """, unsafe_allow_html=True)

                # --- ปุ่มกด: วางไว้ใต้กรอบดำ ---
                if btn_txt == "✅ เสร็จสิ้น":
                    if st.button(btn_txt, key=f"svc_done_{order['id']}", type="primary"):
                        delete_order_from_db(order['id'])
                        st.rerun()
                else:
                    if st.button(btn_txt, key=f"svc_next_{order['id']}"):
                        update_order_status(order['id'], next_status)
                        st.rerun()
                
                st.write("")