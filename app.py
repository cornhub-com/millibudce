import streamlit as st
import pandas as pd
import os
from datetime import datetime

# Səhifə nizamlaması
st.set_page_config(page_title="Milli Büdcə Sistemi", page_icon="🔐", layout="wide")

# Məlumatların saxlanacağı qovluq (yoxdursa yaradırıq)
if not os.path.exists("users_data"):
    os.makedirs("users_data")

# --- FUNKSİYALAR ---
def save_user_data(username, df):
    df.to_csv(f"users_data/{username}.csv", index=False)

def load_user_data(username):
    path = f"users_data/{username}.csv"
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame(columns=["Tarix", "Növ", "Kateqoriya", "Məbləğ (AZN)"])

# --- GİRİŞ / QEYDİYYAT SİSTEMİ ---
if 'user' not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    st.title("🔐 Xoş Gəlmisiniz!")
    tab1, tab2 = st.tabs(["Giriş Et", "Qeydiyyat Ol"])
    
    with tab1:
        u_name = st.text_input("İstifadəçi adı:", key="login_user")
        if st.button("Daxil Ol"):
            if os.path.exists(f"users_data/{u_name}.csv") or u_name == "admin": # Admin və ya mövcud istifadəçi
                st.session_state.user = u_name
                st.rerun()
            else:
                st.error("Bu istifadəçi tapılmadı. Zəhmət olmasa qeydiyyatdan keçin.")
    
    with tab2:
        new_u_name = st.text_input("Yeni istifadəçi adı seçin:", key="reg_user")
        if st.button("Hesab Yarat"):
            if new_u_name and not os.path.exists(f"users_data/{new_u_name}.csv"):
                empty_df = pd.DataFrame(columns=["Tarix", "Növ", "Kateqoriya", "Məbləğ (AZN)"])
                save_user_data(new_u_name, empty_df)
                st.success("Hesab yaradıldı! İndi 'Giriş Et' bölməsindən daxil olun.")
            else:
                st.error("Bu ad artıq götürülüb və ya boşdur.")
    st.stop()

# --- ƏSAS PROQRAM (Giriş etdikdən sonra bura açılır) ---
username = st.session_state.user
st.title(f"💰 {username} üçün Büdcə Meneceri")
st.sidebar.write(f"👤 İstifadəçi: **{username}**")

if st.sidebar.button("Çıxış Et"):
    st.session_state.user = None
    st.rerun()

# İstifadəçinin öz məlumatlarını yükləyirik
df = load_user_data(username)

# --- MƏLUMAT DAXİL ETmə ---
st.sidebar.divider()
st.sidebar.header("➕ Yeni Qeyd")
date = st.sidebar.date_input("Tarix:", datetime.now())
type_choice = st.sidebar.selectbox("Növ:", ["Xərc", "Gəlir"])
category = st.sidebar.selectbox("Kateqoriya:", ["Maaş", "Yemək", "Nəqliyyat", "Ev/İcarə", "Əyləncə", "Digər"])
amount = st.sidebar.number_input("Məbləğ (AZN):", min_value=0.0, step=10.0)

if st.sidebar.button("Yadda Saxla"):
    new_entry = pd.DataFrame([[date.strftime("%Y-%m-%d"), type_choice, category, amount]], 
                            columns=["Tarix", "Növ", "Kateqoriya", "Məbləğ (AZN)"])
    df = pd.concat([df, new_entry], ignore_index=True)
    save_user_data(username, df)
    st.rerun()

# --- ANALİTİKA ---
income = df[df["Növ"] == "Gəlir"]["Məbləğ (AZN)"].sum()
expense = df[df["Növ"] == "Xərc"]["Məbləğ (AZN)"].sum()
balance = income - expense

col1, col2, col3 = st.columns(3)
col1.metric("Gəlirim", f"{income} ₼")
col2.metric("Xərcim", f"{expense} ₼")
col3.metric("Balans", f"{balance} ₼")

st.divider()

# Aİ Məsləhətçi (Yalnız bu istifadəçi üçün)
if income > 0:
    ratio = (expense / income) * 100
    if ratio > 80:
        st.warning(f"💡 {username}, xərclərin gəlirinin {int(ratio)}%-idir. Diqqətli ol!")
    else:
        st.success(f"💡 {username}, büdcən əla vəziyyətdədir!")

st.write("### 📋 Sizin Əməliyyatlarınız")
st.dataframe(df, use_container_width=True)

if not df.empty and st.button("Bütün məlumatlarımı sil"):
    save_user_data(username, pd.DataFrame(columns=["Tarix", "Növ", "Kateqoriya", "Məbləğ (AZN)"]))
    st.rerun()