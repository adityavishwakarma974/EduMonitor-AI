"""Risk decisions shared by training, stored predictions and simulations."""
import numpy as np


def risk_from_probabilities(probabilities, classes, threshold=None):
    """Use the high-risk threshold, then choose among remaining classes."""
    classes = list(classes)
    p = np.asarray(probabilities)
    if threshold is None:
        return np.asarray(classes)[p.argmax(axis=1)]
    high = classes.index("High")
    other = p.copy()
    other[:, high] = -1
    labels = np.asarray(classes)[other.argmax(axis=1)]
    return np.where(p[:, high] >= threshold, "High", labels)
