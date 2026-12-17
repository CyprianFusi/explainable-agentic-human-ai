import json
from pathlib import Path
import numpy as np
from scipy.special import softmax, logsumexp
from scipy.optimize import minimize_scalar
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from .data import FEATURES

class RoutingModel:
    def fit(self, train, cal):
        scaler = StandardScaler().fit(train[list(FEATURES)])
        clf = LogisticRegression(max_iter=500).fit(scaler.transform(train[list(FEATURES)]), train.target)
        self.classes = list(clf.classes_)
        self.mean, self.scale = scaler.mean_, scaler.scale_
        self.coef, self.intercept = clf.coef_, clf.intercept_
        z = self.logits(cal)
        y = np.array([self.classes.index(v) for v in cal.target])
        def loss(log_t):
            a = z / np.exp(log_t)
            return np.mean(logsumexp(a, axis=1) - a[np.arange(len(y)),y])
        self.temperature = float(np.exp(minimize_scalar(loss, bounds=(-3,3), method="bounded").x))
        return self
    def logits(self, frame):
        x = np.asarray(frame[list(FEATURES)], dtype=float)
        return ((x-self.mean)/self.scale) @ self.coef.T + self.intercept
    def predict_proba(self, frame, calibrated=True):
        return softmax(self.logits(frame)/(self.temperature if calibrated else 1), axis=1)
    def explain(self, case):
        x = np.array([case[f] for f in FEATURES], dtype=float)
        z = ((x-self.mean)/self.scale) @ self.coef.T + self.intercept
        p = softmax(z/self.temperature)
        a,b = np.argsort(p)[-2:][::-1]
        terms = ((x-self.mean)/self.scale)*(self.coef[a]-self.coef[b])/self.temperature
        return {"category":self.classes[a], "runner_up":self.classes[b], "confidence":float(p[a]),
                "probabilities":dict(zip(self.classes,map(float,p))),
                "contributions":dict(zip(FEATURES,map(float,terms))),
                "intercept":float((self.intercept[a]-self.intercept[b])/self.temperature),
                "logit_gap":float((z[a]-z[b])/self.temperature)}
    def save(self,path):
        Path(path).write_text(json.dumps({k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in vars(self).items()}, indent=2))
    @classmethod
    def load(cls,path):
        m=cls()
        for k,v in json.loads(Path(path).read_text()).items():
            setattr(m,k,np.asarray(v) if k in ("mean","scale","coef","intercept") else v)
        return m
