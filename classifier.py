"""
classifier.py — Random Forest classifier for CASCADE.

Trains a model that learns to predict each battery pack's grade (A/B/C/D)
from its features. Tests generalization on batches the model has never seen.
Saves the trained model to disk so the optimizer can use it later.
"""

import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# ===== Phase 1: Load training data =====

df = pd.read_csv("batch_1.csv")
print(f"Loaded {df.shape[0]} packs with {df.shape[1]} columns.\n")

# ===== Phase 2: Prepare features and label =====

y = df["realized_grade"]
features = df.drop(columns=["pack_id", "realized_grade"])
X = pd.get_dummies(features, columns=["chemistry"])

print(f"Feature matrix shape: {X.shape}")
print(f"Feature columns: {list(X.columns)}\n")

# ===== Phase 3: Train the Random Forest =====

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

y_pred = model.predict(X)
print(f"Training accuracy: {accuracy_score(y, y_pred):.2%}\n")

print("Feature importance (sorted):")
importances = pd.Series(model.feature_importances_, index=X.columns)
print(importances.sort_values(ascending=False))


# ===== Phase 4: Generalization test =====

def prepare_features(df_input, reference_columns):
    """Apply the same transformations as training, aligned to expected columns."""
    features = df_input.drop(columns=["pack_id", "realized_grade"])
    X_new = pd.get_dummies(features, columns=["chemistry"])
    # Align columns with training data — missing chemistry columns get filled with False
    X_new = X_new.reindex(columns=reference_columns, fill_value=False)
    return X_new


print("\n" + "=" * 60)
print("Generalization test: predicting on unseen batches")
print("=" * 60)

for batch_name in ["batch_2.csv", "batch_3.csv"]:
    df_test = pd.read_csv(batch_name)
    X_test = prepare_features(df_test, X.columns)
    y_test = df_test["realized_grade"]

    y_pred_test = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred_test)

    print(f"\n--- {batch_name} ({len(y_test)} packs) ---")
    print(f"Accuracy: {accuracy:.2%}")
    print("\nConfusion matrix (rows = true, cols = predicted):")
    print("        A   B   C   D")
    cm = confusion_matrix(y_test, y_pred_test, labels=["A", "B", "C", "D"])
    for label, row in zip(["A", "B", "C", "D"], cm):
        print(f"   {label}  {row[0]:3d} {row[1]:3d} {row[2]:3d} {row[3]:3d}")


# ===== Phase 5: Save the trained model =====

# Save both the model AND the feature column order in one file.
# We need the column order so that future predictions use exactly the
# same feature layout the model was trained on.
artifact = {
    "model": model,
    "feature_columns": list(X.columns),
}
joblib.dump(artifact, "cascade_classifier.pkl")
print("\nSaved trained model to cascade_classifier.pkl")