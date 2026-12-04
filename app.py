import json
import os
from pathlib import Path
import streamlit as st
from quiz_engine import generate, validate, score, csv_export, QuizError

st.set_page_config(page_title="PropertyIQ | Employee Quiz Builder",page_icon="🏡",layout="centered")
st.title("🏡 PropertyIQ")
st.caption("AI-powered property industry learning • Independent 99 Group challenge prototype")
st.write("Create a training quiz, review its questions, then test your knowledge.")
if "quiz_version" not in st.session_state: st.session_state.quiz_version=0
with st.sidebar:
    st.header("Quiz settings")
    topic=st.text_input("Topic", "Property agent skills", max_chars=200)
    difficulty=st.selectbox("Difficulty", ["Beginner","Intermediate","Advanced"],index=1)
    language=st.selectbox("Language",["Bahasa Indonesia","English"],index=1)
    count=st.slider("Questions",3,10,5)
    notes=st.text_area("Reference notes (optional)",max_chars=8000,help="Supply verified dated source excerpts for current market, rates or regulatory topics. Do not include confidential data.")
    st.caption("Model: "+os.getenv("OPENAI_MODEL","gpt-4.1-mini"))
    run=st.button("Generate with AI",type="primary",use_container_width=True)
    demo=st.button("Load example quiz",use_container_width=True)
    st.caption("Example mode is pre-generated; it does not call an API.")

def install_quiz(quiz,source):
    st.session_state.quiz=quiz
    st.session_state.source=source
    st.session_state.quiz_version+=1
    st.session_state.result=None

if run:
    if not os.getenv("OPENAI_API_KEY"):
        st.error("Set OPENAI_API_KEY in the environment before starting the app. Example mode works without a key.")
    else:
        try:
            with st.spinner("Generating and validating quiz..."):
                quiz=generate(topic,difficulty,language,count,notes)
                install_quiz(quiz,"Live AI • "+os.getenv("OPENAI_MODEL","gpt-4.1-mini"))
        except QuizError as exc: st.error(str(exc))
        except Exception as exc: st.error(f"Generation unavailable ({type(exc).__name__}). Check API access, quota and connection; try again.")
if demo:
    example=json.loads((Path(__file__).parent/"examples/property_agent_skills.json").read_text(encoding="utf-8"))
    install_quiz(validate(example,5),"Pre-generated ChatGPT example • English • 5 questions")
if "quiz" not in st.session_state:
    st.info("Generate a custom quiz or load the example to try the learning workflow.")
    st.stop()
quiz=st.session_state.quiz
st.subheader(quiz["title"])
st.caption(st.session_state.source)
st.warning("AI content is a draft. Training owners should verify factual accuracy before publishing.")
with st.form("quiz_form_"+str(st.session_state.quiz_version)):
    answers=[]
    for i,q in enumerate(quiz["questions"],1):
        st.markdown(f"**{i}. {q['question']}**")
        selected=st.radio("Choose an answer",list(range(4)),format_func=lambda x,opts=q["options"]: f"{'ABCD'[x]}. {opts[x]}",index=None,key=f"q_{st.session_state.quiz_version}_{i}",label_visibility="collapsed")
        answers.append(selected)
    submitted=st.form_submit_button("Submit answers",type="primary")
if submitted:
    try:
        points=score(quiz,answers)
        st.session_state.result=(points,answers)
    except QuizError as exc:
        st.session_state.result=None
        st.warning(str(exc))
if st.session_state.get("result") is not None:
    points,submitted_answers=st.session_state.result
    st.metric("Quiz score",f"{points}/{len(quiz['questions'])}")
    st.progress(points/len(quiz["questions"]))
    for i,(q,a) in enumerate(zip(quiz["questions"],submitted_answers),1):
        with st.expander(f"{'✓' if a==q['correct_index'] else '✗'} Question {i}"):
            st.write("Your answer:",q["options"][a])
            st.write("Correct answer:",q["options"][q["correct_index"]])
            st.write(q["explanation"])
with st.expander("Trainer view — answer key and explanations"):
    for i,q in enumerate(quiz["questions"],1):
        st.write(f"{i}. {'ABCD'[q['correct_index']]} — {q['options'][q['correct_index']]}: {q['explanation']}")
a,b=st.columns(2)
a.download_button("Export JSON",json.dumps(quiz,ensure_ascii=False,indent=2),"quiz.json","application/json",use_container_width=True)
b.download_button("Export CSV",csv_export(quiz),"quiz.csv","text/csv",use_container_width=True)
st.caption("Prototype: trainer and learner views share one session; no accounts, persistence or production access control.")
