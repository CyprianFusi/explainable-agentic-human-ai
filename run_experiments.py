"""Reproducible held-out benchmarks; no human participants."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import log_loss
from qhse_ai.data import splits
from qhse_ai.model import RoutingModel
from qhse_ai.agents import Coordinator

def calibration_metrics(p,y, classes):
    yi=np.array([classes.index(x) for x in y]); pred=p.argmax(1)
    conf=p.max(1); correct=pred==yi; bins=[]
    for i in range(10):
        mask=(conf>=i/10)&(conf< (i+1)/10 if i<9 else conf<=1)
        if mask.any():
            bins.append(dict(bin=i,count=int(mask.sum()),confidence=float(conf[mask].mean()),accuracy=float(correct[mask].mean())))
    return dict(accuracy=float(correct.mean()),nll=float(log_loss(y,p,labels=classes)),
                brier=float(np.mean(np.sum((p-np.eye(len(classes))[yi])**2,axis=1))),
                ece=sum(b["count"]*abs(b["accuracy"]-b["confidence"]) for b in bins)/len(y)),bins

def benchmark(seed,out):
    d=splits(seed); m=RoutingModel().fit(d["train"],d["cal"]); c=Coordinator(m)
    out.mkdir(parents=True,exist_ok=True); m.save(out/"model.json")
    for name,frame in d.items(): frame.to_csv(out/f"{name}.csv",index=False)
    metrics=[]; policies=[]; predictions=[]; reliability=[]
    for split in ("test","shift"):
        frame=d[split]
        for calibrated in (False,True):
            p=m.predict_proba(frame,calibrated)
            scores,bins=calibration_metrics(p,frame.target,m.classes)
            metrics.append(dict(seed=seed,split=split,calibrated=calibrated,temperature=m.temperature,**scores))
            reliability.extend(dict(seed=seed,split=split,calibrated=calibrated,**b) for b in bins)
        for case in frame.to_dict("records"):
            r=c.run(case); a=r["analysis"]; v=r["verification"]; baseline=r["baseline"]
            predictions.append(dict(seed=seed,split=split,case_id=case["case_id"],target=case["target"],
                predicted=a["category"],confidence=a["confidence"],correct=a["category"]==case["target"],
                complete=case["complete"],rag_top1_correct=bool(r["retrieved"] and r["retrieved"][0]["category"]==case["target"]),
                baseline_supported=not c.verifier.evidence_errors(baseline,a["category"],r["retrieved"]),
                verified_supported=not c.verifier.evidence_errors(r["proposal"],a["category"],r["retrieved"]),
                ready=v["status"]=="review_ready",reasons="; ".join(v["reasons"])))
        part=pd.DataFrame([p for p in predictions if p["split"]==split])
        for policy,mask,support in [
            ("model_only",np.ones(len(part),dtype=bool),None),
            ("model_plus_top1_rag",np.ones(len(part),dtype=bool),"baseline_supported"),
            ("verified_selective",part.ready,"verified_supported")]:
            selected=part[mask]
            policies.append(dict(seed=seed,split=split,policy=policy,n=len(part),review_ready=len(selected),
                 coverage=len(selected)/len(part),accuracy_when_emitted=selected.correct.mean(),
                 supported_when_emitted=selected[support].mean() if support else np.nan,
                 correct_and_emitted=selected.correct.sum()/len(part),
                 top1_retrieval_accuracy=part.rag_top1_correct.mean()))
    # Controlled evidence corruption challenge: one valid and four invalid variants per policy.
    attacks=[]
    for doc in c.knowledge.docs:
        if not doc.current: continue
        retrieved=[vars(doc)]; valid={"source":doc.id,"action":doc.action}
        other=next(d for d in c.knowledge.docs if d.current and d.category!=doc.category)
        old=c.knowledge.by_id["QHSE-OLD"]
        for kind,p,evidence,expected in [
            ("valid",valid,retrieved,True),
            ("wrong_category",{"source":other.id,"action":other.action},[vars(other)],False),
            ("invented",{"source":"FAKE","action":doc.action},retrieved,False),
            ("archived",{"source":old.id,"action":old.action},[vars(old)],False),
            ("altered_action",{"source":doc.id,"action":"Unsubstantiated claim"},retrieved,False),
            ("not_retrieved",valid,[],False)]:
            errors=c.verifier.evidence_errors(p,doc.category,evidence)
            attacks.append(dict(policy=doc.id,variant=kind,expected_supported=expected,predicted_supported=not errors,errors="; ".join(errors)))
    pd.DataFrame(attacks).to_csv(out/"verification_challenge.csv",index=False)
    pd.DataFrame(predictions).to_csv(out/"predictions.csv",index=False)
    pd.DataFrame(metrics).to_csv(out/"calibration.csv",index=False)
    pd.DataFrame(policies).to_csv(out/"decision_policies.csv",index=False)
    rel=pd.DataFrame(reliability); rel.to_csv(out/"reliability.csv",index=False)
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout="constrained")
    for ax,split in zip(axes,("test","shift")):
        ax.plot([0,1],[0,1],"--",color="gray",label="Ideal")
        for flag, group in rel[rel.split==split].groupby("calibrated"):
            ax.plot(group.confidence,group.accuracy,"o-",label="Calibrated" if flag else "Raw")
        ax.set(title=split,xlabel="Mean confidence",ylabel="Observed accuracy",xlim=(0,1),ylim=(0,1)); ax.legend()
    fig.savefig(out/"reliability.png",dpi=140); plt.close(fig)
    pred=pd.DataFrame(predictions)
    curves=[]
    for split,group in pred.groupby("split"):
        for threshold in np.arange(.3,.96,.05):
            sel=group[(group.confidence>=threshold)&group.complete&group.verified_supported]
            curves.append(dict(split=split,threshold=float(threshold),coverage=len(sel)/len(group),
                               risk=1-sel.correct.mean() if len(sel) else np.nan))
    curve=pd.DataFrame(curves); curve.to_csv(out/"risk_coverage.csv",index=False)
    fig,ax=plt.subplots(figsize=(6,4),layout="constrained")
    for split,group in curve.groupby("split"):
        ax.plot(group.coverage,group.risk,"o-",label=split)
    ax.set(xlabel="Coverage",ylabel="Error rate among emitted proposals",title="Selective risk vs coverage"); ax.legend()
    fig.savefig(out/"risk_coverage.png",dpi=140); plt.close(fig)
    return metrics,policies
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--seed",type=int,nargs="+",default=[42,73]); p.add_argument("--output",default="results")
    args=p.parse_args(); root=Path(args.output)
    all_m=[]; all_p=[]
    for seed in args.seed:
        m,p=benchmark(seed,root/f"seed_{seed}"); all_m+=m; all_p+=p
    pd.DataFrame(all_m).to_csv(root/"calibration_all.csv",index=False)
    pd.DataFrame(all_p).to_csv(root/"decision_policies_all.csv",index=False)
    print(pd.DataFrame(all_m).round(4).to_string(index=False))
    print(pd.DataFrame(all_p).round(4).to_string(index=False))
