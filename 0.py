import streamlit as st
from datetime import datetime as dt
import json
import os
import bcrypt
import threading
from streamlit_quill import st_quill
from bs4 import BeautifulSoup
import bleach
from bleach.css_sanitizer import CSSSanitizer
from html import escape
import tempfile
import secrets
import time

st.set_page_config(
    page_title="PYNOTE",
    page_icon="logo.png.png",
    layout="wide" if st.session_state.get("logged_in", False) else "centered"
)

with open("style.css", encoding="utf-8") as file:
    st.markdown(
        f"<style>{file.read()}</style>",
        unsafe_allow_html=True
    )

@st.cache_resource
def get_users_lock():
    return threading.Lock()

@st.cache_resource
def get_documents_lock():
    return threading.Lock()

def save_json(filename, data):

    folder = os.path.dirname(filename) or "."

    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=folder,
        delete=False
    ) as file:

        temporary_filename = file.name

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    os.replace(temporary_filename, filename)

def load_users():

    if os.path.exists("users.json"):

        with open(
            "users.json", "r", encoding="utf-8"
        ) as file:

            return json.load(file)

    return {}

def save_users(users):

    save_json("users.json", users)

def clean_html(content):

    allowed_tags = [
        "p", "br", "strong", "b", "em", "i",
        "u", "s", "strike", "h1", "h2", "h3",
        "h4", "h5", "h6", "ul", "ol", "li",
        "blockquote", "pre", "code", "span",
        "div", "a", "sub", "sup"
    ]

    allowed_attributes = {
        "*": ["class", "style"],
        "a": ["href", "title"]
    }

    css_sanitizer = CSSSanitizer(
        allowed_css_properties=[
            "color",
            "background-color",
            "font-size",
            "font-family",
            "font-weight",
            "font-style",
            "text-decoration",
            "text-align"
        ]
    )

    return bleach.clean(
        content,
        tags=allowed_tags,
        attributes=allowed_attributes,
        protocols=["http", "https", "mailto"],
        css_sanitizer=css_sanitizer,
        strip=True
    )

def convert_to_html(content, content_format):

    if content_format == "html":
        return clean_html(content)

    return "<p>" + escape(content).replace(
        "\n", "<br>"
    ) + "</p>"

def get_plain_text(content):

    soup = BeautifulSoup(
        content,
        "html.parser"
    )

    for element in soup.find_all("br"):
        element.replace_with("\n")

    for element in soup.find_all([
        "p", "div", "li", "h1", "h2",
        "h3", "h4", "h5", "h6",
        "blockquote", "pre"
    ]):
        element.append("\n")

    return soup.get_text().rstrip("\n")

def count_text(content):

    plain_text = get_plain_text(content)

    word_count = len(plain_text.split())
    character_count = len(plain_text)

    return word_count, character_count

def rich_text_editor(label, key, initial_content):

    st.write(label)

    initial_key = key + "_initial"
    content_key = key + "_content"

    if initial_key not in st.session_state:

        st.session_state[initial_key] = initial_content

    if content_key not in st.session_state:

        st.session_state[content_key] = initial_content

    editor_content = st_quill(
        value=st.session_state[initial_key],
        html=True,
        key=key
    )

    if editor_content is not None:

        st.session_state[content_key] = clean_html(
            editor_content
        )

    return st.session_state[content_key]

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "add_section" not in st.session_state:
    st.session_state.add_section = 0

if "name" in st.query_params:
    del st.query_params["name"]

# =====================================
# REGISTRATION, LOGIN AND PASSWORD RESET
# =====================================

if not st.session_state.logged_in:

    st.title("PYNOTE")

    option = st.radio(
        "Choose an option:",
        ["Log In", "Register", "Forgot Password"],
        horizontal=True
    )

    if option == "Register":

        st.header("Create an Account")

        username = st.text_input(
            "Create a username:"
        )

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

                st.warning(
                    "Use only letters and numbers."
                )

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

                        st.warning(
                            "Username already exists."
                        )

                    else:

                        hashed_password = bcrypt.hashpw(
                            password.encode(),
                            bcrypt.gensalt()
                        )

                        users[username] = (
                            hashed_password.decode()
                        )

                        pin = str(
                            secrets.randbelow(10000)
                        ).zfill(4)

                        users[username] = {
                            "password": users[username],
                            "pin": bcrypt.hashpw(
                                pin.encode(),
                                bcrypt.gensalt()
                            ).decode(),
                            "attempts": 0,
                            "locked_until": 0
                        }

                        save_users(users)

                        st.info(
                            "Your private recovery PIN: "
                            + pin
                            + ". Save it somewhere safe."
                        )

                        st.success(
                            "Account created! You can now log in."
                        )

    elif option == "Log In":

        st.header("Login Page")

        username = st.text_input(
            "Enter your username:"
        )

        password = st.text_input(
            "Enter your password:",
            type="password"
        )

        if st.button("Log In"):

            username = username.strip().upper()

            with get_users_lock():

                users = load_users()

            if (
                username in users
                and len(password.encode()) <= 72
            ):

                if bcrypt.checkpw(
                    password.encode(),
                    (
                        users[username]["password"]
                        if isinstance(users[username], dict)
                        else users[username]
                    ).encode()
                ):

                    st.session_state.name = username

                    st.session_state.logged_in = True

                    st.rerun()

                else:

                    st.error(
                        "Invalid username or password."
                    )

            else:

                st.error(
                    "Invalid username or password."
                )

    elif option == "Forgot Password":

        st.header("Reset Password")

        username = st.text_input(
            "Enter your username:"
        )

        pin = st.text_input(
            "Enter your private PIN:",
            type="password",
            max_chars=4
        )

        password = st.text_input(
            "New password:",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm new password:",
            type="password"
        )

        if st.button("Reset Password"):

            username = username.strip().upper()

            if len(password) < 8 or len(password.encode()) > 72:

                st.warning(
                    "Use at least 8 characters and no more than 72 bytes."
                )

            elif password != confirm_password:

                st.warning("Passwords do not match.")

            else:

                with get_users_lock():

                    users = load_users()

                    record = users.get(username)

                    if not isinstance(record, dict) or not record.get("pin"):

                        st.error(
                            "Invalid username or recovery PIN."
                        )

                    elif time.time() < record.get("locked_until", 0):

                        st.error(
                            "Too many attempts. Try again in 30 minutes."
                        )

                    elif (
                        len(pin) == 4
                        and pin.isascii()
                        and pin.isdigit()
                        and bcrypt.checkpw(
                            pin.encode(),
                            record["pin"].encode()
                        )
                    ):

                        record["password"] = bcrypt.hashpw(
                            password.encode(),
                            bcrypt.gensalt()
                        ).decode()

                        record["attempts"] = 0
                        record["locked_until"] = 0

                        save_users(users)

                        st.success(
                            "Password changed! You can now log in."
                        )

                    else:

                        record["attempts"] = (
                            record.get("attempts", 0) + 1
                        )

                        if record["attempts"] >= 5:

                            record["locked_until"] = (
                                time.time() + 1800
                            )

                            record["attempts"] = 0

                        save_users(users)

                        st.error(
                            "Invalid username or recovery PIN."
                        )

# =====================================
# PYNOTE DASHBOARD
# =====================================

else:

    st.title(
        "Welcome, " + st.session_state.name + "!"
    )

    # =====================================
    # IMPROVED SIDEBAR
    # =====================================

    with st.sidebar:

        st.image("logo.png.png", width=100)

        st.button(
            "＋ New Document",
            use_container_width=True,
            type="primary"
        )

        search = st.text_input(
            "Search notes",
            placeholder="Search documents..."
        )

        st.divider()

        st.subheader("My Documents")

        st.caption(
            "Your documents will appear here."
        )

        st.divider()

        st.button(
            "☆ Favourites",
            use_container_width=True
        )

        st.button(
            "Recycle Bin",
            use_container_width=True
        )

        st.divider()

        st.button(
            "Settings",
            use_container_width=True
        )

    # =====================================
    # LIVE CLOCK
    # =====================================

    @st.fragment(run_every=1)
    def clock():

        current_time = dt.now()

        st.write(
            "Current time:",
            current_time.strftime("%I:%M:%S %p")
        )

    clock()

    # =====================================
    # DOCUMENT STORAGE
    # =====================================

    os.makedirs("documents", exist_ok=True)

    username = st.session_state.name

    filename = "documents/" + username + ".json"

    if "document_loaded" not in st.session_state:

        document = {}

        if os.path.exists(filename):

            with get_documents_lock():

                with open(
                    filename,
                    "r",
                    encoding="utf-8"
                ) as file:

                    document = json.load(file)

        saved_title = document.get("title", "")

        saved_content = document.get("content", "")

        saved_sections = document.get("sections", [])

        content_format = document.get(
            "format", "plain"
        )

        st.session_state.main_title = saved_title

        st.session_state.main_content = convert_to_html(
            saved_content,
            content_format
        )

        st.session_state.add_section = len(
            saved_sections
        )

        st.session_state.saved_sections = []

        st.session_state.last_saved = document.get(
            "last_saved", ""
        )

        st.session_state.previous_document = None

        for section in saved_sections:

            st.session_state.saved_sections.append({

                "title": section.get("title", ""),

                "content": convert_to_html(
                    section.get("content", ""),
                    content_format
                )

            })

        st.session_state.document_loaded = True

    # =====================================
    # WRITING EDITOR
    # =====================================

    title = st.text_input(
        "Give your notes a title:",
        key="main_title"
    )

    content = rich_text_editor(
        "Your notes:",
        "main_editor",
        st.session_state.main_content
    )

    word_count, character_count = count_text(content)

    word_col, char_col = st.columns(2)

    word_col.metric("Words", word_count)

    char_col.metric("Characters", character_count)

    col1, col2, col3, col4 = st.columns(4)

    add_button = col1.button("Add Section")

    cancel_button = col2.button("Cancel")

    save_button = col3.button("Save")

    submit_button = col4.button("Submit")

    if add_button:

        st.session_state.saved_sections.append({
            "title": "",
            "content": ""
        })

        st.session_state.add_section += 1

    if cancel_button:

        if st.session_state.add_section > 0:

            index = st.session_state.add_section - 1

            st.session_state.saved_sections.pop()

            st.session_state.add_section -= 1

            keys = [
                "title" + str(index),
                "editor" + str(index),
                "editor" + str(index) + "_initial",
                "editor" + str(index) + "_content"
            ]

            for key in keys:

                st.session_state.pop(key, None)

    sections = []

    total_words = word_count

    total_characters = character_count

    for i in range(st.session_state.add_section):

        st.divider()

        st.subheader("Section " + str(i + 1))

        saved_section = (
            st.session_state.saved_sections[i]
        )

        section_title = st.text_input(
            "Enter section title:",
            value=saved_section["title"],
            key="title" + str(i)
        )

        section_content = rich_text_editor(
            "Enter section content:",
            "editor" + str(i),
            saved_section["content"]
        )

        section_words, section_characters = count_text(
            section_content
        )

        st.caption(
            "Words: " + str(section_words)
            + " | Characters: "
            + str(section_characters)
        )

        total_words += section_words

        total_characters += section_characters

        section = {
            "title": section_title,
            "content": section_content
        }

        sections.append(section)

    # =====================================
    # DOCUMENT STATISTICS
    # =====================================

    st.divider()

    st.subheader("Document Statistics")

    stat1, stat2, stat3 = st.columns(3)

    stat1.metric("Total Words", total_words)

    stat2.metric("Total Characters", total_characters)

    stat3.metric(
        "Sections",
        st.session_state.add_section
    )

    # =====================================
    # AUTOMATIC SAVING
    # =====================================

    document = {
        "title": title,
        "content": content,
        "sections": sections,
        "format": "html"
    }

    if (
        document != st.session_state.previous_document
        or save_button
    ):

        last_saved = dt.now().strftime(
            "%d %B %Y, %I:%M:%S %p"
        )

        document_to_save = {
            **document,
            "last_saved": last_saved
        }

        try:

            with get_documents_lock():

                save_json(
                    filename,
                    document_to_save
                )

            st.session_state.previous_document = document

            st.session_state.last_saved = last_saved

            if save_button:

                st.success(
                    "Your writing has been saved!"
                )

        except OSError:

            st.error(
                "Unable to save your notes. Please try again."
            )

    if (
        st.session_state.last_saved
        and document == st.session_state.previous_document
    ):

        st.caption(
            "✓ All changes saved | Last saved: "
            + st.session_state.last_saved
        )

    # =====================================
    # DOCUMENT PREVIEW
    # =====================================

    if submit_button:

        st.divider()

        st.header("Document Preview")

        st.subheader(title)

        st.markdown(
            clean_html(content),
            unsafe_allow_html=True
        )

        for section in sections:

            st.subheader(section["title"])

            st.markdown(
                clean_html(section["content"]),
                unsafe_allow_html=True
            )

    # =====================================
    # LOGOUT
    # =====================================

    if st.button("Log Out"):

        st.query_params.clear()

        st.session_state.clear()

        st.rerun()
