"""Deterministic, auditable multi-agent orchestration with extractive RAG."""
from dataclasses import dataclass, asdict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .data import CATEGORIES, PHRASES

@dataclass(frozen=True)
class Document:
    id: str
    category: str
    version: str
    current: bool
    text: str
    action: str
def policies():
    docs=[]
    for i,(c,p) in enumerate(zip(CATEGORIES,PHRASES)):
        action=f"Ask the {c.replace('_',' ')} records owner to confirm and document the discrepancy."
        docs.append(Document(f"QHSE-{i+1:02d}",c,"2.0",True,
                             f"Synthetic policy for {c.replace('_',' ')}: {p}. {action}",action))
    docs.append(Document("QHSE-OLD","document_control","1.0",False,
                         "Archived outdated procedure revision revision gaps. Obsolete policy.",
                         "Use the archived routing process."))
    return docs
class KnowledgeAgent:
    def __init__(self, docs=None):
        self.docs=list(policies() if docs is None else docs)
        self.by_id={d.id:d for d in self.docs}
        self.vectorizer=TfidfVectorizer(ngram_range=(1,2))
        self.matrix=self.vectorizer.fit_transform([d.text for d in self.docs])
    def retrieve(self, query, k=3):
        s=cosine_similarity(self.vectorizer.transform([query]),self.matrix)[0]
        order=sorted(range(len(s)),key=lambda i:(-s[i],self.docs[i].id))
        return [dict(**asdict(self.docs[i]),score=float(s[i])) for i in order[:k] if s[i]>0]
class AnalysisAgent:
    def __init__(self,model): self.model=model
    def analyse(self,case): return self.model.explain(case)
class VerificationAgent:
    def __init__(self,knowledge,threshold=.70):
        self.knowledge=knowledge; self.threshold=threshold
    def evidence_errors(self,proposal, category, retrieved):
        d=self.knowledge.by_id.get(proposal.get("source"))
        errors=[]
        if d is None: return ["Unknown source"]
        if d.id not in {r["id"] for r in retrieved}: errors.append("Source not retrieved")
        if not d.current: errors.append("Archived source")
        if d.category!=category: errors.append("Source does not support predicted category")
        if proposal.get("action")!=d.action or d.action not in d.text:
            errors.append("Action not supported verbatim")
        return errors
    def verify(self,case,analysis,proposal,retrieved):
        reasons=self.evidence_errors(proposal,analysis["category"],retrieved)
        if not bool(case["complete"]): reasons.append("Case record incomplete")
        if analysis["confidence"]<self.threshold: reasons.append("Below confidence threshold")
        return {"status":"review_ready" if not reasons else "needs_review","reasons":reasons}
class Coordinator:
    def __init__(self,model,threshold=.70):
        self.knowledge=KnowledgeAgent()
        self.analysis=AnalysisAgent(model)
        self.verifier=VerificationAgent(self.knowledge,threshold)
    def run(self,case):
        retrieved=self.knowledge.retrieve(case["narrative"])
        a=self.analysis.analyse(case)
        # RAG baseline uses top lexical result; verified agent selects current aligned hit.
        first=retrieved[0] if retrieved else {}
        baseline={"source":first.get("id"),"action":first.get("action")}
        selected=next((d for d in retrieved if d["current"] and d["category"]==a["category"]),{})
        proposal={"source":selected.get("id"),"action":selected.get("action")}
        v=self.verifier.verify(case,a,proposal,retrieved)
        return {"analysis":a,"retrieved":retrieved,"baseline":baseline,"proposal":proposal,
                "verification":v,"trace":["Knowledge: ranked synthetic policies using TF-IDF",
                "Analysis: four-class calibrated routing model",
                "Verification: source provenance, policy version, action, confidence and completeness",
                "Human: final review required; no operational action"]}
def explanation(result,audience="plain"):
    a=result["analysis"]; v=result["verification"]
    category=a["category"].replace("_"," ")
    source=result["proposal"]["source"] or "none"
    status="Ready for human review" if v["status"]=="review_ready" else "More evidence or review needed"
    if audience=="technical":
        return (f"Route: {category}; calibrated p={a['confidence']:.3f}; source={source}. "
                f"Top-vs-runner calibrated logit gap={a['logit_gap']:.3f}; "
                f"feature contributions={a['contributions']}; intercept={a['intercept']:.3f}. "
                f"{status}. Reasons: {', '.join(v['reasons']) or 'No gate violations'}.")
    strongest=max(a["contributions"],key=a["contributions"].get)
    return (f"The suggested records team is {category}. The model estimates {a['confidence']:.0%} confidence; "
            f"the strongest contribution relative to the next choice is {strongest.replace('_',' ')}. "
            f"Supporting synthetic policy: {source}. {status}. "
            f"{'; '.join(v['reasons']) or 'A person must still confirm the recommendation.'}")
