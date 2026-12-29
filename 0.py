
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
        if name:
            st.session_state.name = name
            st.session_state.logged_in = True

            st.query_params["name"] = name

            st.rerun()
        else:
            st.warning('Please enter your name to log in.')

else:

    st.title('Welcome, ' + st.session_state.name + '!')

    @st.fragment(run_every=1)
    def clock():
        current_time = dt.now()
        st.write("Current time:", current_time.strftime("%I:%M:%S %p"))

    clock()


    saved_title = ""
    saved_content = ""

    if os.path.exists("writing.json"):

        with open("writing.json", "r") as file:
            document = json.load(file)

            saved_title = document["title"]
            saved_content = document["content"]

    title = st.text_input(
        'Give your creation a title: ',
        value=saved_title,
        key="main_title"
    )

    content = st.text_area(
        'Create your creation: ',
        value=saved_content,
        key="main_content"
    )

    if st.button('Add Section'):
        st.session_state.add_section += 1

    if st.button('Cancel'):
        if st.session_state.add_section > 0:
            st.session_state.add_section -= 1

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

        document = {
            "title": title,
            "content": content
        }

        with open("writing.json", "w") as file:
            json.dump(document, file)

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
