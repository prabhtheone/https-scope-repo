from detect import detect_one
from risk_scoring import assess_risk

def predict(data):
    return assess_risk(detect_one(data))
