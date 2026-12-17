from pathlib import Path
import json
import pandas as pd
import streamlit as st
from qhse_ai.data import CATEGORIES, FEATURES
from qhse_ai.model import RoutingModel
from qhse_ai.agents import Coordinator, explanation
from qhse_ai.review import ReviewStore
from qhse_ai.learning import ITEMS, next_item, evaluate
ROOT=Path(__file__).parent
st.set_page_config(page_title="QHSE Collaborative AI Lab",layout="wide")
st.title("Explainable Agentic AI · Human–AI Collaboration")
st.warning("Research demonstrator only. Synthetic administrative QHSE cases; no real workplace decisions or operational safety advice.")
@st.cache_resource
def coordinator(): return Coordinator(RoutingModel.load(ROOT/"results/seed_42/model.json"))
@st.cache_data
def cases(name): return pd.read_csv(ROOT/f"results/seed_42/{name}.csv")
page=st.sidebar.radio("Workspace",["Case investigation","Benchmark results","Collaborative learning","Review audit","Study protocol"])
if page=="Case investigation":
    split=st.sidebar.selectbox("Test population",["test","shift"])
    frame=cases(split)
    cid=st.sidebar.selectbox("Case",frame.case_id)
    case=frame[frame.case_id==cid].iloc[0].drop("target").to_dict()
    r=coordinator().run(case); a=r["analysis"]; v=r["verification"]
    audience=st.radio("Explanation audience",["plain","technical"],horizontal=True)
    st.subheader("Case evidence")
    st.write(case["narrative"])
    st.write("Record complete:",case["complete"])
    st.dataframe(pd.DataFrame([dict(signal=f,value=case[f]) for f in FEATURES]),hide_index=True)
    a1,a2,a3=st.columns(3)
    a1.metric("Suggested route",a["category"].replace("_"," "))
    a2.metric("Calibrated confidence",f"{a['confidence']:.1%}")
    a3.metric("Verification",v["status"].replace("_"," "))
    st.subheader("Explanation")
    st.write(explanation(r,audience))
    st.bar_chart(pd.Series(a["probabilities"],name="Probability"))
    if audience=="technical":
        st.bar_chart(pd.Series(a["contributions"],name="Calibrated logit contribution"))
    st.subheader("Retrieved evidence")
    for doc in r["retrieved"]:
        with st.expander(f"{doc['id']} · v{doc['version']} · {'current' if doc['current'] else 'archived'} · {doc['score']:.3f}"):
            st.write(doc["text"])
    st.write("Proposed administrative action:",r["proposal"]["action"] or "No supported action")
    if v["reasons"]: st.error("; ".join(v["reasons"]))
    with st.expander("Observable agent trace"):
        for s in r["trace"]: st.write(s)
    st.subheader("Human decision")
    st.caption("Approval records a research review only. It never executes a workplace action.")
    with st.form("review"):
        reviewer=st.text_input("Reviewer pseudonym")
        opts=["approve","reject","request_evidence","override"] if v["status"]=="review_ready" else ["reject","request_evidence","override"]
        decision=st.selectbox("Decision",opts)
        override=st.selectbox("Override category (used only for override)",CATEGORIES)
        why=st.text_area("Rationale")
        submit=st.form_submit_button("Record review")
    if submit:
        store=ReviewStore(ROOT/"reviews.sqlite")
        try:
            store.submit(case,r,decision,reviewer,why,override if decision=="override" else None)
            st.success("Review logged locally.")
        except ValueError as e: st.error(str(e))
        finally: store.close()
    with st.expander("Synthetic reference label (reveal after review)"):
        st.write(frame[frame.case_id==cid].iloc[0].target)
elif page=="Benchmark results":
    st.subheader("Held-out calibration and selective decision benchmarks")
    st.dataframe(pd.read_csv(ROOT/"results/calibration_all.csv"),hide_index=True)
    st.dataframe(pd.read_csv(ROOT/"results/decision_policies_all.csv"),hide_index=True)
    seed=st.selectbox("Experiment seed",[42,73])
    st.image(str(ROOT/f"results/seed_{seed}/reliability.png"))
    st.image(str(ROOT/f"results/seed_{seed}/risk_coverage.png"))
    st.caption("Coverage is automated proposal readiness, not human approval. Human effectiveness has not been measured.")
elif page=="Collaborative learning":
    st.subheader("Microlearning: appropriate reliance")
    history=st.session_state.setdefault("learning_history",{})
    if "learning_feedback" in st.session_state:
        feedback=st.session_state.learning_feedback
        (st.success if feedback["correct"] else st.warning)(feedback["feedback"])
    key=next_item(history)
    st.progress(sum(v is True for v in history.values())/len(ITEMS))
    if key is None:
        st.success("All practice topics answered correctly. This is practice completion, not a validated learning outcome.")
    else:
        item=ITEMS[key]
        st.write(item["prompt"])
        answer=st.radio("Choose a response",item["options"],key=f"quiz_{key}",index=None)
        if st.button("Check answer"):
            if answer is None: st.info("Choose an answer first.")
            else:
                x=evaluate(key,answer); history[key]=x["correct"]
                st.session_state.learning_feedback=x
                st.rerun()
    if st.button("Restart practice"):
        st.session_state.learning_history={}
        st.session_state.pop("learning_feedback",None)
        st.rerun()
    st.info("Incorrect topics repeat until answered correctly. Review logs may inform future policy design after adjudication; there is no automatic model retraining.")
elif page=="Review audit":
    s=ReviewStore(ROOT/"reviews.sqlite")
    try: rows=s.export()
    finally: s.close()
    st.dataframe(pd.DataFrame(rows),hide_index=True)
    st.download_button("Export local review log",json.dumps(rows,indent=2),file_name="review_log.json",mime="application/json")
else:
    st.markdown((ROOT/"docs/study_protocol.md").read_text())
