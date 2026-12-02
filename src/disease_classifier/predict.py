from utils import get_model, dataframe
from joblib import load


def predict_disease(symptoms: list[str]) -> str:
    model = load(get_model())
    all_symptoms = dataframe().columns[1:]

    data = [int(symptom in symptoms and symptom != 'diseases') for symptom in all_symptoms]

    pred = model.predict([data])[0]
    return pred


def predict_disease_with_reasoning(symptoms: list[str]) -> tuple[str, str]:
    model = load(get_model())
    all_symptoms = list(dataframe().columns[1:])
    data = [int(symptom in symptoms and symptom != 'diseases') for symptom in all_symptoms]

    prediction = model.predict([data])[0]
    tree = model.tree_
    node = 0
    rules = []

    while tree.children_left[node] != tree.children_right[node]:
        feature_index = tree.feature[node]
        feature_name = all_symptoms[feature_index]
        threshold = tree.threshold[node]
        present = data[feature_index] > threshold
        outcome = 'present' if present else 'not present'
        rules.append(f'- {feature_name} was {outcome}.')
        node = tree.children_right[node] if present else tree.children_left[node]

    if rules:
        reasoning = '\n'.join(rules)
    else:
        reasoning = 'The decision tree returned a prediction without any symptom checks.'

    return prediction, reasoning