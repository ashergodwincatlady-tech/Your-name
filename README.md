# PYNOTE

**Write • Learn**

A modern Python-powered note-taking application by PySpoils, built with Streamlit. PYNOTE provides a simple environment for writing, formatting, organising and saving personal notes.

## Live application

[Launch PYNOTE](https://pynote-by-pyspoils.streamlit.app)

## Features

- User registration and login with bcrypt password hashing.
- Separate personal documents for registered users.
- Rich text editing with bold, italic, underline, headings, colours and lists.
- Automatic document saving when changes reach the server.
- Manual saving and last-saved timestamps.
- Add or remove additional note sections.
- Word and character counters for individual sections and the entire document.
- Formatted document preview.
- Live server clock and logout functionality.
- Custom PYNOTE branding and logo.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Web interface |
| Streamlit Quill | Rich text editor |
| bcrypt | Password hashing |
| BeautifulSoup | HTML parsing and text counting |
| Bleach | HTML sanitization |
| tinycss2 | CSS parsing |
| JSON | Local account and document storage |

## Installation

Clone or download this repository, open its folder in a terminal, and install the dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
streamlit run 0.py
```

Open `http://localhost:8501` in your browser.

## Dependencies

The `requirements.txt` file should contain:

```text
streamlit>=1.37
bcrypt
streamlit-quill
beautifulsoup4
bleach
tinycss2
```

## How to use PYNOTE

1. Open the application and register an account.
2. Log in with your username and password.
3. Enter a title and start writing your notes.
4. Use the rich text toolbar to format your writing.
5. Click **Add Section** to create additional sections.
6. Click **Cancel** to remove the last additional section.
7. Check your word and character counts.
8. Wait for the automatic saving confirmation or click **Save**.
9. Click **Submit** to preview your formatted document.
10. Log out when finished.

## Project structure

```text
PYNOTE/
├── 0.py
├── logo.png
├── requirements.txt
├── README.md
├── .gitignore
├── users.json          # Generated at runtime
└── documents/          # Generated at runtime
    └── USERNAME.json
```

## Privacy and storage

Passwords are hashed using bcrypt rather than stored as plain text. Each account has its own JSON document. Account records and documents should not be committed to a public repository.

Recommended `.gitignore`:

```gitignore
users.json
documents/
__pycache__/
.venv/
.streamlit/secrets.toml
```

## Current limitations

PYNOTE is a learning project and is not production-ready. It currently supports one document per account. Local JSON storage on Streamlit Community Cloud may be lost during restarts or redeployments. Automatic saving occurs when editor changes reach Python, not necessarily after every keystroke. Simultaneous editing may overwrite changes. Refreshing the page may require logging in again. Do not rely on the app as the sole storage location for important or sensitive notes.

## Future improvements

- Persistent database storage.
- Multiple documents and folders per account.
- Document search and version history.
- PDF and Word export.
- Password recovery and stronger authentication protections.
- Dark and light themes.
- Collaborative editing.

## About the project

PYNOTE is a PySpoils project created to explore practical Python programming, web application development and digital note-taking.

**PYNOTE — Write • Learn**
