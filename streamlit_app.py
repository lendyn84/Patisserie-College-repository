from dataclasses import dataclass
from html import escape
from pathlib import Path
from random import Random

import streamlit as st


@dataclass(frozen=True)
class Lesson:
    id: str
    title: str
    theory: str
    practice: str
    diagram: str
    question: str
    answer: str
    distractor_a: str
    distractor_b: str


def load_curriculum(path):
    modules = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            lessons = modules.setdefault(line[2:], [])
        elif line.strip():
            lessons.append(Lesson(*line.split("|")))
    return modules


MODULES = load_curriculum(Path(__file__).with_name("curriculum.txt"))
LESSONS = tuple(lesson for module in MODULES.values() for lesson in module)
BY_ID = {lesson.id: lesson for lesson in LESSONS}
VIDEOS = {
    "spuiten": ("Spuitzak vullen en vasthouden", "King Arthur Baking", "https://www.youtube.com/watch?v=ox9haZ4WVIM"),
    "tartelette": ("Vier decoratieve spuitbewegingen", "King Arthur Baking", "https://www.youtube.com/watch?v=bz9I-yxYB-s"),
    "temper": ("Tempereren met de entmethode", "Callebaut", "https://www.youtube.com/watch?v=34vckZ_GIlU"),
}
VIDEO_LINKS = {
    "creme": ("Banketbakkersroom maken · King Arthur Baking",
              "https://www.kingarthurbaking.com/videos/bake-it-better-with-kye/how-to-make-pastry-cream"),
}
ILLUSTRATIONS = {
    "blader": ("De vouwlagen van een enkele toer", "fold", ("Uitgerold", "Eerste vouw", "Tweede vouw")),
    "spuiten": ("Van druk geven tot loslaten", "pipe", ("Spuitdop boven het papier", "Dop vormen", "Optillen")),
    "entremets": ("Doorsnede van een entremets", "layers", ("Glazuur", "Mousse met fruitinsert", "Biscuit")),
}

st.set_page_config(page_title="Patisserie College", page_icon="🍰", layout="centered")
st.markdown("""
<style>
.block-container {max-width: 860px; padding-top: 3rem;}
h1,h2,h3 {font-family: Georgia, serif;}
.course-kicker {color:#783129; font-size:.82rem; font-weight:700; letter-spacing:.12em;
 text-transform:uppercase; margin:0 0 .45rem;}
.technique {list-style:none; padding:0; display:flex; flex-wrap:wrap; gap:.55rem;}
.technique li {background:#f5ece2; border-radius:.4rem; padding:.55rem .75rem;}
.technique li span {color:#783129; font-weight:700; margin-right:.4rem;}
.plate {display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:.55rem;
 background:#f5ece2; border-radius:.6rem; padding:1rem .65rem; margin:.6rem 0;}
.plate-cell {text-align:center; font-size:.85rem; display:grid; justify-items:center; gap:.6rem;}
.shape {height:70px; width:64px; display:grid; align-items:end; justify-items:center; position:relative;}
.fold .shape i {display:block; position:absolute; width:45px; height:18px; border:1px solid #925b49;
 background:#efc899; left:10px;}
.fold .shape i:nth-child(1) {bottom:3px;}
.fold .shape i:nth-child(2) {bottom:21px;}
.fold .shape i:nth-child(3) {bottom:39px;}
.fold .plate-cell:nth-child(2) i:nth-child(1) {bottom:25px; background:#cf8b71;}
.fold .plate-cell:nth-child(3) i:nth-child(1) {bottom:25px; background:#cf8b71;}
.fold .plate-cell:nth-child(3) i:nth-child(3) {bottom:29px; background:#e4a77d;}
.pipe .shape {border-bottom:2px solid #ad8b7b;}
.pipe .shape i:first-child {position:absolute; top:5px; width:30px; height:38px; background:#8b3d34;
 clip-path:polygon(0 0,100% 0,56% 100%,44% 100%);}
.pipe .plate-cell:nth-child(2) i:first-child {top:14px;}
.pipe .plate-cell:nth-child(n+2) i:nth-child(2) {width:38px; height:16px;
 background:#edba8e; border-radius:60% 60% 0 0;}
.layers .shape i {position:absolute; width:60px; height:11px; bottom:10px; background:#c5936c;}
.layers .plate-cell:nth-child(-n+2) i:nth-child(2) {height:32px; bottom:21px; background:#edba8e;}
.layers .plate-cell:nth-child(-n+2) i:nth-child(3) {width:33px; height:8px; bottom:33px; background:#9a4146;}
.layers .plate-cell:first-child i:nth-child(2) {border-top:5px solid #9a4146;}
</style>
""", unsafe_allow_html=True)


def completed_lessons():
    return set(st.query_params.get("afgerond", "").split(",")) & BY_ID.keys()


def set_completion(lesson_id, done):
    completed = completed_lessons()
    if done:
        completed.add(lesson_id)
    else:
        completed.discard(lesson_id)
    st.query_params["afgerond"] = ",".join(lesson.id for lesson in LESSONS if lesson.id in completed)


def open_lesson(lesson_id=None):
    if lesson_id:
        st.query_params["les"] = lesson_id
    else:
        st.query_params.pop("les", None)


def show_progress(completed):
    count = len(completed)
    st.progress(count / len(LESSONS), text=f"{count} van {len(LESSONS)} lessen afgerond")


def show_dashboard(completed):
    st.title("Patisserie College")
    st.write("Van mise-en-place en spuittechniek tot je eigen tartelettes, éclairs en entremets.")
    show_progress(completed)
    next_lesson = next((lesson for lesson in LESSONS if lesson.id not in completed), None)
    if next_lesson:
        st.button(
            f"{'Verder met' if completed else 'Start met'} {next_lesson.title}",
            type="primary", on_click=open_lesson, args=(next_lesson.id,),
        )
    else:
        st.success("Je hebt het hele leerpad afgerond.")
    st.subheader("Leerpad")
    for number, (module, lessons) in enumerate(MODULES.items(), 1):
        count = sum(lesson.id in completed for lesson in lessons)
        expanded = next_lesson in lessons if next_lesson else False
        with st.expander(f"{number}. {module} · {count}/{len(lessons)} afgerond", expanded=expanded):
            for lesson in lessons:
                label = f"✓ {lesson.title}" if lesson.id in completed else lesson.title
                st.button(label, key=f"open-{lesson.id}", on_click=open_lesson, args=(lesson.id,))


def show_illustration(lesson):
    if lesson.id in ILLUSTRATIONS:
        label, style, captions = ILLUSTRATIONS[lesson.id]
        cells = "".join(
            f'<div class="plate-cell"><div class="shape" aria-hidden="true">'
            f'<i></i><i></i><i></i></div><span>{escape(caption)}</span></div>'
            for caption in captions
        )
        st.markdown(
            f'<div class="plate {style}" role="group" aria-label="{escape(label)}">{cells}</div>',
            unsafe_allow_html=True,
        )
    if lesson.diagram:
        steps = "".join(
            f"<li><span>{number}</span>{escape(step)}</li>"
            for number, step in enumerate(lesson.diagram.split(" → "), 1)
        )
        st.markdown(f'<ol class="technique">{steps}</ol>', unsafe_allow_html=True)


def show_lesson(lesson, completed):
    st.button("← Naar het leerpad", on_click=open_lesson)
    index = LESSONS.index(lesson)
    module = next(name for name, lessons in MODULES.items() if lesson in lessons)
    st.markdown(f'<p class="course-kicker">{escape(module)} · Les {index + 1} van {len(LESSONS)}</p>',
                unsafe_allow_html=True)
    st.title(lesson.title)
    st.write(lesson.theory)
    show_illustration(lesson)

    if lesson.id in VIDEOS:
        title, creator, url = VIDEOS[lesson.id]
        with st.expander(f"Video · {title}"):
            st.caption(f"{creator} · Engelstalig")
            st.video(url)
            st.link_button("Open op YouTube", url)
    if lesson.id in VIDEO_LINKS:
        title, url = VIDEO_LINKS[lesson.id]
        st.link_button(f"Video · {title}", url)

    st.subheader("Aan de werkbank")
    st.write(lesson.practice)
    st.subheader("Kennischeck")
    options = [lesson.answer, lesson.distractor_a, lesson.distractor_b]
    Random(lesson.id).shuffle(options)
    with st.form(f"quiz-{lesson.id}"):
        selected = st.radio(lesson.question, options, index=None, key=f"answer-{lesson.id}")
        if st.form_submit_button("Controleer antwoord"):
            if selected is None:
                st.info("Kies eerst een antwoord.")
            elif selected == lesson.answer:
                st.success("Goed gedaan. Dit klopt.")
            else:
                st.warning("Bekijk de uitleg hierboven en probeer het opnieuw.")

    done = lesson.id in completed
    st.button(
        "Markeer als opnieuw te doen" if done else "Markeer les als afgerond",
        type="secondary" if done else "primary",
        on_click=set_completion, args=(lesson.id, not done),
    )
    if done:
        st.caption("✓ Afgerond")
    left, right = st.columns(2)
    if index:
        left.button("← Vorige les", on_click=open_lesson, args=(LESSONS[index - 1].id,))
    if index + 1 < len(LESSONS):
        right.button("Volgende les →", on_click=open_lesson, args=(LESSONS[index + 1].id,))
    show_progress(completed)


completed = completed_lessons()
selected_lesson = BY_ID.get(st.query_params.get("les"))
if selected_lesson:
    show_lesson(selected_lesson, completed)
else:
    show_dashboard(completed)

st.divider()
st.caption("Bewaar de actuele link als bladwijzer om later verder te gaan. Je voortgang staat in die link.")
