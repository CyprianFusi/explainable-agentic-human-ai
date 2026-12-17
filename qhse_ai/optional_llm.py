"""Optional narrative paraphrase only. Never used for decision or evidence."""
def paraphrase(client, model, verified_explanation):
    reply=client.chat.completions.create(model=model,messages=[
        {"role":"system","content":"Paraphrase the supplied synthetic QHSE explanation into accessible language. Do not add factual claims, advice, or change the decision. Output an unverified draft for human checking."},
        {"role":"user","content":verified_explanation}],temperature=0)
    return {"draft":reply.choices[0].message.content,"status":"unverified_optional_draft"}
