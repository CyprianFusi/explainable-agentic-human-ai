from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
from qhse_ai.data import splits, FEATURES
from qhse_ai.model import RoutingModel
from qhse_ai.agents import Coordinator, explanation
from qhse_ai.review import ReviewStore, fingerprint, learning_feedback
from qhse_ai.optional_llm import paraphrase
@pytest.fixture(scope="module")
def setup():
    d=splits(42); return d,RoutingModel().fit(d["train"],d["cal"])
def test_splits(setup):
    d,_=setup
    assert d["test"].equals(splits(42)["test"])
    ids=[set(v.case_id) for v in d.values()]
    assert sum(map(len,ids))==len(set.union(*ids))
def test_probability(setup):
    d,m=setup
    p=m.predict_proba(d["shift"])
    assert np.allclose(p.sum(axis=1),1) and np.isfinite(p).all() and m.temperature>0
def test_exact_local_attribution(setup):
    d,m=setup
    a=m.explain(d["test"].iloc[0])
    assert a["logit_gap"]==pytest.approx(sum(a["contributions"].values())+a["intercept"])
def test_serialization(setup,tmp_path):
    d,m=setup; path=tmp_path/"model.json"; m.save(path)
    assert np.allclose(m.predict_proba(d["test"]),RoutingModel.load(path).predict_proba(d["test"]))
def test_retrieval_and_tampering(setup):
    _,m=setup; c=Coordinator(m)
    doc=c.knowledge.by_id["QHSE-02"]
    ret=c.knowledge.retrieve(doc.text)
    assert ret[0]["id"]==doc.id
    valid={"source":doc.id,"action":doc.action}
    assert c.verifier.evidence_errors(valid,doc.category,ret)==[]
    for p,cat,r in [(dict(valid,action="false"),doc.category,ret),(dict(valid,source="unknown"),doc.category,ret),
                    (valid,"supplier_quality",ret),(valid,doc.category,[])]:
        assert c.verifier.evidence_errors(p,cat,r)
    archived=c.knowledge.by_id["QHSE-OLD"]
    assert c.verifier.evidence_errors({"source":archived.id,"action":archived.action},archived.category,[vars(archived)])
def test_gate_and_audiences(setup):
    d,m=setup; c=Coordinator(m); case=d["test"].iloc[0].to_dict(); case["complete"]=False
    r=c.run(case)
    assert r["verification"]["status"]=="needs_review"
    assert "Case record incomplete" in r["verification"]["reasons"]
    assert "confidence" in explanation(r)
    assert "logit gap" in explanation(r,"technical")
def test_review(setup,tmp_path):
    d,m=setup; c=Coordinator(m); case=d["test"].iloc[0].to_dict(); case["complete"]=False
    r=c.run(case); s=ReviewStore(tmp_path/"review.sqlite")
    with pytest.raises(ValueError): s.submit(case,r,"approve","R1","because")
    with pytest.raises(ValueError): s.submit(case,r,"reject","R1","")
    s.submit(case,r,"request_evidence","R1","Incomplete file")
    s.submit(case,r,"override","R1","Reviewed independently","supplier_quality")
    rows=s.export(); assert len(rows)==2 and rows[0]["fingerprint"]==fingerprint(case,r)
    assert fingerprint(dict(case,complete=True),r)!=rows[0]["fingerprint"]
    s.close()
def test_ground_truth_not_used(setup):
    d,m=setup; c=Coordinator(m); case=d["test"].iloc[0].to_dict()
    assert c.run(case)==c.run({k:v for k,v in case.items() if k!="target"})
def test_learning():
    assert learning_feedback("Ask for evidence")["correct"]
    assert not learning_feedback("Approve immediately")["correct"]
def test_optional_llm_mock():
    class Mock:
        def create(self,**kwargs):
            assert kwargs["temperature"]==0
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Draft"))])
    c=SimpleNamespace(chat=SimpleNamespace(completions=Mock()))
    assert paraphrase(c,"mock","synthetic")["status"]=="unverified_optional_draft"
def test_dashboard():
    from streamlit.testing.v1 import AppTest
    at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py")).run(timeout=30)
    assert not at.exception
    at.sidebar.radio[0].set_value("Benchmark results").run()
    assert not at.exception
    at.sidebar.radio[0].set_value("Collaborative learning").run()
    assert not at.exception
def test_adaptive_practice():
    from qhse_ai.learning import next_item,evaluate,ITEMS
    history={}
    assert next_item(history)=="missing"
    history["missing"]=evaluate("missing","Approve immediately")["correct"]
    assert next_item(history)=="missing"
    history["missing"]=evaluate("missing",ITEMS["missing"]["correct"])["correct"]
    assert next_item(history)=="archive"
    assert next_item({k:True for k in ITEMS}) is None
def test_approve_requires_ready(setup,tmp_path):
    d,m=setup; c=Coordinator(m)
    case=next(row for row in d["test"].to_dict("records") if c.run(row)["verification"]["status"]=="review_ready")
    r=c.run(case); s=ReviewStore(tmp_path/"approval.sqlite")
    s.submit(case,r,"approve","R2","Checked current record")
    assert s.export()[0]["decision"]=="approve"
    s.close()
