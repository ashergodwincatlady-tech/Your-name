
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
import uuid


# =====================================
# PAGE CONFIGURATION
# =====================================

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


# =====================================
# FILE LOCKS
# =====================================

@st.cache_resource
def get_users_lock():
    return threading.Lock()


@st.cache_resource
def get_documents_lock():
    return threading.Lock()


# =====================================
# JSON STORAGE
# =====================================

def save_json(filename, data):

    folder = os.path.dirname(filename) or "."

    os.makedirs(folder, exist_ok=True)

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


# =====================================
# MULTIPLE DOCUMENTS
# =====================================

def get_user_folder(username):

    folder = os.path.join(
        "documents",
        username
    )

    os.makedirs(folder, exist_ok=True)

    return folder


def get_document_path(username, document_id):

    return os.path.join(
        get_user_folder(username),
        document_id + ".json"
    )


def create_document(username):

    document_id = uuid.uuid4().hex

    document = {
        "id": document_id,
        "title": "",
        "content": "",
        "sections": [],
        "format": "html",
        "last_saved": ""
    }

    filename = get_document_path(
        username,
        document_id
    )

    with get_documents_lock():

        save_json(filename, document)

    return document_id


def load_documents(username):

    folder = get_user_folder(username)

    documents = {}

    with get_documents_lock():

        for filename in os.listdir(folder):

            if filename.endswith(".json"):

                path = os.path.join(
                    folder,
                    filename
                )

                with open(
                    path,
                    "r",
                    encoding="utf-8"
                ) as file:

                    document = json.load(file)

                document_id = filename[:-5]

                documents[document_id] = document

    return documents


def load_document(username, document_id):

    filename = get_document_path(
        username,
        document_id
    )

    with get_documents_lock():

        with open(
            filename,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)


def migrate_old_document(username):

    old_filename = os.path.join(
        "documents",
        username + ".json"
    )

    new_filename = get_document_path(
        username,
        "original_document"
    )

    with get_documents_lock():

        if (
            os.path.exists(old_filename)
            and not os.path.exists(new_filename)
        ):

            with open(
                old_filename,
                "r",
                encoding="utf-8"
            ) as file:

                document = json.load(file)

            document["id"] = "original_document"

            save_json(
                new_filename,
                document
            )


def clear_editor_state():

    keys = [
        "document_loaded",
        "main_title",
        "main_content",
        "saved_sections",
        "previous_document",
        "last_saved",
        "add_section"
    ]

    for key in list(st.session_state.keys()):

        if (
            key in keys
            or key.startswith("main_editor")
            or key.startswith("section_title_")
            or key.startswith("section_editor_")
        ):

            st.session_state.pop(key, None)

    st.session_state.add_section = 0


# =====================================
# HTML CLEANING
# =====================================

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


# =====================================
# RICH TEXT EDITOR
# =====================================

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


# =====================================
# SESSION STATE
# =====================================

if "logged_in" not in st.session_state:

    st.session_state.logged_in = False

if "add_section" not in st.session_state:

    st.session_state.add_section = 0

if "name" in st.query_params:

    del st.query_params["name"]


# =====================================
# REGISTRATION AND LOGIN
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

                        pin = str(
                            secrets.randbelow(10000)
                        ).zfill(4)

                        users[username] = {
                            "password": hashed_password.decode(),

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


    # =====================================
    # PASSWORD RECOVERY
    # =====================================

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

            if (
                len(password) < 8
                or len(password.encode()) > 72
            ):

                st.warning(
                    "Use at least 8 characters and no more than 72 bytes."
                )

            elif password != confirm_password:

                st.warning("Passwords do not match.")

            else:

                with get_users_lock():

                    users = load_users()

                    record = users.get(username)

                    if (
                        not isinstance(record, dict)
                        or not record.get("pin")
                    ):

                        st.error(
                            "Invalid username or recovery PIN."
                        )

                    elif time.time() < record.get(
                        "locked_until", 0
                    ):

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

    username = st.session_state.name

    migrate_old_document(username)

    documents = load_documents(username)


    # Create the first document if needed

    if not documents:

        document_id = create_document(username)

        documents = load_documents(username)


    # Select an active document

    if (
        "active_document" not in st.session_state
        or st.session_state.active_document not in documents
    ):

        st.session_state.active_document = next(
            iter(documents)
        )

        clear_editor_state()


    # Apply document switching before creating widgets

    if "pending_document" in st.session_state:

        st.session_state.active_document = (
            st.session_state.pop("pending_document")
        )

        clear_editor_state()


    if "editor_version" not in st.session_state:

        st.session_state.editor_version = 0


    active_document = st.session_state.active_document

    filename = get_document_path(
        username,
        active_document
    )


    # =====================================
    # SIDEBAR
    # =====================================

    selected_document = None

    with st.sidebar:

        st.image(
            "logo.png.png",
            width=100
        )

        new_document_button = st.button(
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

        found_documents = 0

        for document_id, saved_document in documents.items():

            document_title = (
                saved_document.get("title", "").strip()
                or "Untitled Document"
            )

            document_text = get_plain_text(
                saved_document.get("content", "")
            )

            section_text = " ".join(
                section.get("title", "") + " " +
                get_plain_text(section.get("content", ""))
                for section in saved_document.get("sections", [])
            )

            searchable_text = (
                document_title + " " +
                document_text + " " +
                section_text
            ).lower()

            if search.lower().strip() in searchable_text:

                found_documents += 1

                if document_id == active_document:

                    button_label = "▸ " + document_title

                else:

                    button_label = "📄 " + document_title

                if st.button(
                    button_label,
                    key="open_" + document_id,
                    use_container_width=True
                ):

                    selected_document = document_id

        if found_documents == 0:

            st.caption("No documents found.")

        st.divider()

        if st.button(
            "☆ Favourites",
            use_container_width=True
        ):

            st.info("Favourites coming soon.")

        if st.button(
            "Recycle Bin",
            use_container_width=True
        ):

            st.info("Recycle Bin coming soon.")

        st.divider()

        if st.button(
            "Settings",
            use_container_width=True
        ):

            st.info("Settings coming soon.")

        logout_button = st.button(
            "Log Out",
            use_container_width=True
        )


    # =====================================
    # WELCOME MESSAGE AND CLOCK
    # =====================================

    st.title(
        "Welcome, " + username + "!"
    )

    @st.fragment(run_every=1)
    def clock():

        current_time = dt.now()

        st.write(
            "Current time:",
            current_time.strftime("%I:%M:%S %p")
        )

    clock()


    # =====================================
    # LOAD ACTIVE DOCUMENT
    # =====================================

    if "document_loaded" not in st.session_state:

        document = load_document(
            username,
            active_document
        )

        saved_title = document.get(
            "title", ""
        )

        saved_content = document.get(
            "content", ""
        )

        saved_sections = document.get(
            "sections", []
        )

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

    editor_suffix = (
        active_document
        + "_"
        + str(st.session_state.editor_version)
    )

    content = rich_text_editor(
        "Your notes:",
        "main_editor_" + editor_suffix,
        st.session_state.main_content
    )

    word_count, character_count = count_text(
        content
    )

    word_col, char_col = st.columns(2)

    word_col.metric(
        "Words",
        word_count
    )

    char_col.metric(
        "Characters",
        character_count
    )


    # =====================================
    # DOCUMENT ACTIONS
    # =====================================

    col1, col2, col3, col4 = st.columns(4)

    add_button = col1.button(
        "Add Section"
    )

    cancel_button = col2.button(
        "Cancel"
    )

    save_button = col3.button(
        "Save"
    )

    submit_button = col4.button(
        "Submit"
    )


    if add_button:

        st.session_state.saved_sections.append({

            "title": "",

            "content": ""

        })

        st.session_state.add_section += 1


    if cancel_button:

        if st.session_state.add_section > 0:

            index = (
                st.session_state.add_section - 1
            )

            st.session_state.saved_sections.pop()

            st.session_state.add_section -= 1

            section_key = (
                "section_editor_"
                + editor_suffix
                + "_"
                + str(index)
            )

            keys = [

                "section_title_"
                + editor_suffix
                + "_"
                + str(index),

                section_key,

                section_key + "_initial",

                section_key + "_content"

            ]

            for key in keys:

                st.session_state.pop(
                    key, None
                )


    # =====================================
    # ADDITIONAL SECTIONS
    # =====================================

    sections = []

    total_words = word_count

    total_characters = character_count


    for i in range(st.session_state.add_section):

        st.divider()

        st.subheader(
            "Section " + str(i + 1)
        )

        saved_section = (
            st.session_state.saved_sections[i]
        )

        section_title = st.text_input(
            "Enter section title:",
            value=saved_section["title"],
            key=(
                "section_title_"
                + editor_suffix
                + "_"
                + str(i)
            )
        )

        section_content = rich_text_editor(
            "Enter section content:",
            (
                "section_editor_"
                + editor_suffix
                + "_"
                + str(i)
            ),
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

        sections.append({

            "title": section_title,

            "content": section_content

        })


    # =====================================
    # DOCUMENT STATISTICS
    # =====================================

    st.divider()

    st.subheader("Document Statistics")

    stat1, stat2, stat3 = st.columns(3)

    stat1.metric(
        "Total Words",
        total_words
    )

    stat2.metric(
        "Total Characters",
        total_characters
    )

    stat3.metric(
        "Sections",
        st.session_state.add_section
    )


    # =====================================
    # AUTOMATIC SAVING
    # =====================================

    document = {

        "id": active_document,

        "title": title,

        "content": content,

        "sections": sections,

        "format": "html"

    }

    save_successful = True

    title_changed = (
        title != documents[active_document].get(
            "title", ""
        )
    )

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

            save_successful = False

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

            st.subheader(
                section["title"]
            )

            st.markdown(
                clean_html(section["content"]),
                unsafe_allow_html=True
            )


    # =====================================
    # CREATE AND SWITCH DOCUMENTS
    # =====================================

    if save_successful:

        if logout_button:

            st.query_params.clear()

            st.session_state.clear()

            st.rerun()


        elif new_document_button:

            new_id = create_document(username)

            st.session_state.pending_document = new_id

            st.session_state.editor_version += 1

            st.rerun()


        elif (
            selected_document is not None
            and selected_document != active_document
        ):

            st.session_state.pending_document = (
                selected_document
            )

            st.session_state.editor_version += 1

            st.rerun()


        elif title_changed and not submit_button:

            st.rerun()
