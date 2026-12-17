"""Human-facing adaptive practice, not online model retraining."""
ITEMS={
 "missing": {"prompt":"The model is highly confident, but evidence is incomplete. What next?",
             "options":["Approve immediately","Ask for evidence","Ignore the missing record"],
             "correct":"Ask for evidence","feedback":"Confidence does not establish completeness."},
 "archive":{"prompt":"A retrieved policy is archived. What should you do?",
            "options":["Use it unchanged","Find a current policy","Trust the highest similarity score"],
            "correct":"Find a current policy","feedback":"Similarity is not proof of policy currency."},
 "disagreement":{"prompt":"The model suggests training records, but reviewed evidence points to supplier quality. What next?",
                  "options":["Follow the model regardless","Document a human override","Automatically retrain the model"],
                  "correct":"Document a human override","feedback":"Human authority includes documented correction; do not silently train on unverified feedback."},
}
def next_item(history):
    """Repeat incorrectly answered topics first, then introduce unseen topics."""
    for key in ITEMS:
        if history.get(key) is False: return key
    for key in ITEMS:
        if key not in history: return key
    return None
def evaluate(key,answer):
    item=ITEMS[key]
    if answer not in item["options"]: raise ValueError("Unknown answer")
    return {"correct":answer==item["correct"],"feedback":item["feedback"]}
