import streamlit as st
import requests
import os

# 1. Берем адрес из переменной окружения (которую мы задали в docker-compose)
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# 2. Настройка страницы
st.set_page_config(page_title="RAG Недвижимость", page_icon="🏠")
st.title("AI-Консультант по недвижимости")
st.markdown("Задайте вопрос, и я найду лучшие квартиры из базы данных.")

# 3. Инициализация истории чата
if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. Отображение истории
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. Поле ввода
if prompt := st.chat_input("Например: Хочу светлую студию с ремонтом"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 6. Отправка запроса на FastAPI (используем BACKEND_URL)
    with st.chat_message("assistant"):
        with st.spinner("Ищу квартиры и думаю..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/chat",  # <-- ИСПОЛЬЗУЕМ ПЕРЕМЕННУЮ
                    json={"query": prompt},
                    timeout=60
                )

                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "Пустой ответ")
                else:
                    answer = f"Ошибка сервера: {response.status_code}"
            except requests.exceptions.ConnectionError:
                answer = "Ошибка: Сервер FastAPI не запущен. Запусти uvicorn!"
            except Exception as e:
                answer = f"Ошибка: {str(e)}"

            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})