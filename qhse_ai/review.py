import hashlib, json, sqlite3
from datetime import datetime, timezone
from .data import CATEGORIES
DECISIONS=("approve","reject","request_evidence","override")
def fingerprint(case,result):
    payload={"case":{k:case[k] for k in case if k!="target"},"result":result}
    return hashlib.sha256(json.dumps(payload,sort_keys=True,default=str).encode()).hexdigest()
class ReviewStore:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY, fingerprint TEXT, case_id TEXT, decision TEXT,
        reviewer TEXT, reason TEXT, override_category TEXT, timestamp TEXT)""")
    def submit(self,case,result,decision,reviewer,reason,override_category=None):
        if decision not in DECISIONS or not reviewer.strip() or not reason.strip():
            raise ValueError("Decision, reviewer pseudonym and rationale required")
        if decision=="approve" and result["verification"]["status"]!="review_ready":
            raise ValueError("Cannot approve a gated proposal; request evidence or explicitly override")
        if decision=="override" and override_category not in CATEGORIES:
            raise ValueError("Valid override category required")
        if decision!="override" and override_category is not None:
            raise ValueError("Override category only valid for override")
        self.db.execute("INSERT INTO reviews(fingerprint,case_id,decision,reviewer,reason,override_category,timestamp) VALUES(?,?,?,?,?,?,?)",
                        (fingerprint(case,result),case["case_id"],decision,reviewer.strip(),reason.strip(),override_category,
                         datetime.now(timezone.utc).isoformat()))
        self.db.commit()
    def export(self):
        cursor=self.db.execute("SELECT * FROM reviews ORDER BY id")
        return [dict(zip([d[0] for d in cursor.description],row)) for row in cursor.fetchall()]
    def close(self): self.db.close()
def learning_feedback(answer):
    correct=answer=="Ask for evidence"
    return {"correct":correct,"feedback":"Correct: missing or unreliable evidence requires human follow-up." if correct else
            "Not quite: confidence alone cannot establish evidence quality. Ask for evidence before approval."}
