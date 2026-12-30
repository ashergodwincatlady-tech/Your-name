
import streamlit as st
from datetime import datetime as dt
import json
import os
import bcrypt
import threading

@st.cache_resource
def get_users_lock():
    return threading.Lock()

def load_users():

    if os.path.exists("users.json"):

        with open("users.json", "r", encoding="utf-8") as file:
            return json.load(file)

    return {}

def save_users(users):

    with open("users.json", "w", encoding="utf-8") as file:
        json.dump(users, file, indent=4)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "add_section" not in st.session_state:
    st.session_state.add_section = 0

if "name" in st.query_params:
    del st.query_params["name"]

if not st.session_state.logged_in:

    st.title("PYNOTE")

    option = st.radio(
        "Choose an option:",
        ["Log In", "Register"],
        horizontal=True
    )

    if option == "Register":

        st.header("Create an Account")

        username = st.text_input("Create a username:")

        password = st.text_input(
            "Create a password:",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm your password:",
            type="password"
        )

        if st.button("Register"):

            username = username.strip().upper()

            if not username.isalnum():
                st.warning("Use only letters and numbers.")

            elif len(username) > 50:
                st.warning("Username is too long.")

            elif len(password) < 8:
                st.warning(
                    "Password must contain at least 8 characters."
                )

            elif len(password.encode()) > 72:
                st.warning("Password is too long.")

            elif password != confirm_password:
                st.warning("Passwords do not match.")

            else:

                with get_users_lock():

                    users = load_users()

                    if username in users:
                        st.warning("Username already exists.")

                    else:

                        hashed_password = bcrypt.hashpw(
                            password.encode(),
                            bcrypt.gensalt()
                        )

                        users[username] = hashed_password.decode()

                        save_users(users)

                        st.success(
                            "Account created! You can now log in."
                        )

    elif option == "Log In":

        st.header("Login Page")

        username = st.text_input("Enter your username:")

        password = st.text_input(
            "Enter your password:",
            type="password"
        )

        if st.button("Log In"):

            username = username.strip().upper()

            with get_users_lock():
                users = load_users()

            if username in users and len(password.encode()) <= 72:

                if bcrypt.checkpw(
                    password.encode(),
                    users[username].encode()
                ):

                    st.session_state.name = username
                    st.session_state.logged_in = True

                    st.rerun()

                else:
                    st.error("Invalid username or password.")

            else:
                st.error("Invalid username or password.")

else:

    st.title(
        "Welcome, " + st.session_state.name + "!"
    )

    @st.fragment(run_every=1)
    def clock():

        current_time = dt.now()

        st.write(
            "Current time:",
            current_time.strftime("%I:%M:%S %p")
        )

    clock()

    os.makedirs("documents", exist_ok=True)

    username = st.session_state.name

    filename = "documents/" + username + ".json"

    saved_title = ""
    saved_content = ""
    saved_sections = []

    if "document_loaded" not in st.session_state:

        if os.path.exists(filename):

            with open(filename, "r", encoding="utf-8") as file:
                document = json.load(file)

            saved_title = document.get("title", "")
            saved_content = document.get("content", "")
            saved_sections = document.get("sections", [])

        st.session_state.main_title = saved_title
        st.session_state.main_content = saved_content
        st.session_state.add_section = len(saved_sections)

        for i in range(len(saved_sections)):

            st.session_state["title" + str(i)] = (
                saved_sections[i]["title"]
            )

            st.session_state["content" + str(i)] = (
                saved_sections[i]["content"]
            )

        st.session_state.document_loaded = True

    title = st.text_input(
        "Give your notes a title:",
        key="main_title"
    )

    content = st.text_area(
        "Your notes:",
        key="main_content"
    )


    word_count = len(content.split())
    character_count = len(content)

    word_col, char_col = st.columns(2)

    word_col.metric("Words", word_count)
    char_col.metric("Characters", character_count)


    col1, col2, col3, col4 = st.columns(4)

    add_button = col1.button("Add Section")
    cancel_button = col2.button("Cancel")
    save_button = col3.button("Save")
    submit_button = col4.button("Submit")

    if add_button:
        st.session_state.add_section += 1

    if cancel_button:

        if st.session_state.add_section > 0:
            st.session_state.add_section -= 1


    for i in range(st.session_state.add_section):

        st.subheader("Section " + str(i + 1))

        section_title = st.text_input(
            "Enter section title:",
            key="title" + str(i)
        )

        section_content = st.text_area(
            "Enter section content:",
            key="content" + str(i)
        )


        section_words = len(section_content.split())
        section_characters = len(section_content)

        st.caption(
            "Words: " + str(section_words)
            + " | Characters: " + str(section_characters)
        )


    total_words = word_count
    total_characters = character_count

    for i in range(st.session_state.add_section):

        section_text = st.session_state.get(
            "content" + str(i), ""
        )

        total_words += len(section_text.split())
        total_characters += len(section_text)


    st.divider()

    st.subheader("Document Statistics")

    stat1, stat2, stat3 = st.columns(3)

    stat1.metric("Total Words", total_words)
    stat2.metric("Total Characters", total_characters)
    stat3.metric("Sections", st.session_state.add_section)


    if save_button:

        sections = []

        for i in range(st.session_state.add_section):

            section = {

                "title": st.session_state.get(
                    "title" + str(i), ""
                ),

                "content": st.session_state.get(
                    "content" + str(i), ""
                )

            }

            sections.append(section)

        document = {
            "title": title,
            "content": content,
            "sections": sections
        }

        with open(filename, "w", encoding="utf-8") as file:
            json.dump(document, file, indent=4)

        st.success("Your writing has been saved!")


    if submit_button:

        st.header(title)
        st.write(content)

        for i in range(st.session_state.add_section):

            section_title = st.session_state.get(
                "title" + str(i), ""
            )

            section_content = st.session_state.get(
                "content" + str(i), ""
            )

            st.subheader(section_title)
            st.write(section_content)


    if st.button("Log Out"):

        st.query_params.clear()
        st.session_state.clear()
        st.rerun()
