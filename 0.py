
import streamlit as st
from datetime import datetime as dt
import json
import os

if "logged_in" not in st.session_state:

    if "name" in st.query_params:
        st.session_state.name = st.query_params["name"]
        st.session_state.logged_in = True

    else:
        st.session_state.logged_in = False

if 'add_section' not in st.session_state:
    st.session_state.add_section = 0



if not st.session_state.logged_in:

    st.title('Login Page')

    name = st.text_input('Enter your name: ')
    age = st.number_input('Enter your age: ', min_value=0)

    when_you_were_born = st.number_input(
        'Enter when you were born: ',
        min_value=1900,
        max_value=2026
    )

    if st.button('Log In'):
        if any(character.isalnum() for character in name):
            st.session_state.name = name.strip()
            st.session_state.logged_in = True

            st.query_params["name"] = name.strip()

            st.rerun()
        else:
            st.warning('Please enter a valid name to log in.')



else:

    st.title('Welcome, ' + st.session_state.name + '!')

    # Live clock

    @st.fragment(run_every=1)
    def clock():
        current_time = dt.now()
        st.write("Current time:", current_time.strftime("%I:%M:%S %p"))

    clock()

    # Create a separate document for each username

    os.makedirs("documents", exist_ok=True)

    username = st.session_state.name.lower().strip()

    username = "".join(
        character for character in username
        if character.isalnum()
    )

    if not username:
        st.warning("Invalid username. Please log in again.")
        st.query_params.clear()
        st.session_state.clear()
        st.rerun()

    filename = "documents/" + username + ".json"

    # Load saved writing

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

            st.session_state['title' + str(i)] = saved_sections[i]["title"]

            st.session_state['content' + str(i)] = saved_sections[i]["content"]

        st.session_state.document_loaded = True

    # Main writing area

    title = st.text_input(
        'Give your creation a title: ',
        key="main_title"
    )

    content = st.text_area(
        'Create your creation: ',
        key="main_content"
    )


    if st.button('Add Section'):
        st.session_state.add_section += 1

    # Remove section

    if st.button('Cancel'):
        if st.session_state.add_section > 0:
            st.session_state.add_section -= 1

    # Display additional sections

    for i in range(st.session_state.add_section):

        st.subheader('Section ' + str(i + 1))

        section_title = st.text_input(
            'Enter section title:',
            key='title' + str(i)
        )

        section_content = st.text_area(
            'Enter section content:',
            key='content' + str(i)
        )


    if st.button('Save'):

        sections = []

        for i in range(st.session_state.add_section):

            section = {
                "title": st.session_state.get(
                    'title' + str(i), ''
                ),

                "content": st.session_state.get(
                    'content' + str(i), ''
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


    if st.button('Submit'):

        st.header(title)
        st.write(content)

        for i in range(st.session_state.add_section):

            section_title = st.session_state.get(
                'title' + str(i), ''
            )

            section_content = st.session_state.get(
                'content' + str(i), ''
            )

            st.subheader(section_title)
            st.write(section_content)


    if st.button('Log Out'):
        st.query_params.clear()
        st.session_state.clear()
        st.rerun()
