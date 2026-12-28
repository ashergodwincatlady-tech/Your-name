import streamlit as st

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title('Login Page')
    name = st.text_input('Enter your name: ')
    age = st.number_input('Enter your age: ', min_value=0)
    when_you_were_born = st.number_input('Enter when you were born: ', min_value=1900, max_value=2024)
    
    if st.button('Log In'):
       if name:
        st.session_state.name = name
        st.session_state.logged_in = True
        st.rerun()
    else:
        st.warning('Please enter your name to log in.')

else:
    st.title('Welcome, ' + st.session_state.name + '!')
    title = st.text_input('Give your creation a title: ')
    content = st.text_area('create your creation: ')

if st.button('Submit'):
    st.header(title)
    st.write(content)


if 'add_section' not in st.session_state:
    st.session_state.add_section = False

if 'add_section' in st.session_state:
    if st.button('add section'):
        st.session_state.add_section = True

if st.session_state.add_section:
    section_title = st.text_input('Enter section title: ')
    section_content = st.text_area('Enter section content: ')

    if st.button('Add Section'):
        st.subheader(section_title)
        st.write(section_content)
        
    if st.button('Cancel Section'):
        st.session_state.add_section = False

    if st.button('Submit Section'):
        st.subheader(section_title)
        st.write(section_content)

if st.button('Log Out'):
    st.session_state.logged_in = False
    st.rerun()
