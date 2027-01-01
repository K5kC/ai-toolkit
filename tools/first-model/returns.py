# /// script
# requires-python = ">=3.10"
# dependencies = ["scikit-learn>=1.5", "pandas>=2"]
# ///
"""A first scikit-learn model: will this order come back? The orders are invented."""
import numpy as np
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def make_orders(n=2000, seed=0):
    """Clothes and late parcels come back more often. We made this rule up."""
    rng = np.random.default_rng(seed)
    orders = pd.DataFrame({
        "price": rng.uniform(5, 200, n).round(2),
        "days_late": rng.poisson(1.5, n),
        "category": rng.choice(["clothes", "kitchen", "books"], n),
    })
    push = (orders["category"].map({"clothes": 1.4, "kitchen": -0.6, "books": -1.8})
            + 0.5 * orders["days_late"] + 0.006 * orders["price"] - 1.5)
    orders["returned"] = rng.random(n) < 1 / (1 + np.exp(-push))
    return orders


def build(model):
    prepare = make_column_transformer(
        (StandardScaler(), ["price", "days_late"]),
        (OneHotEncoder(handle_unknown="ignore"), ["category"]),
    )
    return make_pipeline(prepare, model)


def spread(X, y, splits=40):
    """Score the same kind of model on many different test sets."""
    scores = []
    for seed in range(splits):
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=seed, stratify=y)
        scores.append(build(LogisticRegression()).fit(X_train, y_train).score(X_test, y_test))
    return np.array(scores)


def main():
    orders = make_orders()
    X = orders[["price", "days_late", "category"]]
    y = orders["returned"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=0, stratify=y)

    candidates = {
        "always the same answer": DummyClassifier(),
        "logistic regression": LogisticRegression(),
        "random forest": RandomForestClassifier(random_state=0),
    }
    for name, model in candidates.items():
        scores = cross_val_score(build(model), X_train, y_train, cv=5)
        print(f"{name:24} {scores.mean():.1%}  (from {scores.min():.1%} to {scores.max():.1%})")

    best = build(LogisticRegression()).fit(X_train, y_train)
    print(f"\nnew orders, never seen:  {best.score(X_test, y_test):.1%}")
    order = pd.DataFrame([{"price": 80, "days_late": 4, "category": "clothes"}])
    print(f"late clothes order:      {best.predict_proba(order)[0, 1]:.0%} chance of a return")
    scores = spread(X, y)
    print(f"\n40 different test sets:  {scores.mean():.1%}  (from {scores.min():.1%} to {scores.max():.1%})")


if __name__ == "__main__":
    main()
