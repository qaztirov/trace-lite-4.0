import streamlit as st

def menu(pages, labels, language):
    icons=['▦','⇄','◇','⌘','◎','♧','▤','✦','▣','⚙','▣','◈','⌘','◉','◷','▥']
    if st.session_state.get('page') not in pages:
        st.session_state.page=pages[0]
    def select(page):
        st.session_state.page=page
    for i,page in enumerate(pages):
        if i in (0,6):
            st.markdown('---')
            headings={'Русский':['АНАЛИТИКА','ИНСТРУМЕНТЫ'],'Қазақша':['ТАЛДАУ','ҚҰРАЛДАР'],'English':['ANALYTICS','TOOLS']}
            st.caption(headings[language][int(i==6)])
        st.button(icons[i]+'   '+labels[page],key='nav_'+str(i),type='primary' if st.session_state.page==page else 'secondary',use_container_width=True,on_click=select,args=(page,))
    return st.session_state.page
