import streamlit as st
from database import load_menu_data_from_db, upload_image_to_storage, add_menu_item_to_db
from translations import T

def show_admin_page(CATEGORIES):
    st.title(T('admin_title'))
    
    with st.form("add_menu_form"):
        st.subheader("เพิ่มเมนูใหม่")
        name = st.text_input("ชื่ออาหาร")
        price = st.number_input("ราคา", min_value=0)
        cat = st.selectbox("หมวดหมู่", CATEGORIES)
        file = st.file_uploader("เลือกรูปภาพ", type=['jpg', 'png', 'jpeg'])
        
        if st.form_submit_button("บันทึกรายการ"):
            if name and file:
                img_url = upload_image_to_storage(file)
                if img_url:
                    add_menu_item_to_db(name, price, cat, img_url)
                    st.success("บันทึกสำเร็จ!")
                    st.rerun()
            else:
                st.warning("กรุณากรอกข้อมูลให้ครบ")