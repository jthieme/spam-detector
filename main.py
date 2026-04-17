import kagglehub
import pandas as pd
import json
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report

#update the detect_spam function so that it can retrieve the contents of the json file and update the model with the new data, and then use the updated model to make a prediction on the email text input by the user, and return the prediction result along with a confidence score.

def detect_spam(email_text):
    # Download latest version
    path1 = kagglehub.dataset_download("uciml/sms-spam-collection-dataset")
    path2 = kagglehub.dataset_download("zeeshanyounas001/email-spam-detection")
    path3 = kagglehub.dataset_download("lightningforpython/spam-or-not")

    # Load the datasets
    df1 = pd.read_csv(path1 + "/spam.csv", encoding="latin-1")
    df2 = pd.read_csv(path2 + "/spam.csv", encoding="latin-1")
    df3 = pd.read_csv(path3 + "/spam.csv", encoding="latin-1")

    # Standardize column names
    df1 = df1[["v1", "v2"]].rename(columns={"v1": "label", "v2": "message"})
    df2 = df2[["v1", "v2"]].rename(columns={"v1": "label", "v2": "message"})
    df3 = df3[["Category", "Message"]].rename(columns={"Category": "label", "Message": "message"})

    # Combine datasets
    df = pd.concat([df1, df2, df3], ignore_index=True)

    # Load additional data from JSON file if it exists
    try:
        with open('feedback.json', 'r') as f:
            new_data = json.load(f)
        new_df = pd.DataFrame(new_data)
        df = pd.concat([df, new_df], ignore_index=True)
    except FileNotFoundError:
        pass

    # Remove rows with missing messages
    df = df.dropna(subset=["message"])

    # prepare data for training
    X = df["message"]  # messages
    y = df["label"]  # labels (ham/spam)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train a simple model
    model = make_pipeline(CountVectorizer(), MultinomialNB())
    model.fit(X_train, y_train)

    # Evaluate the model
    y_pred = model.predict([email_text])

    # return model prediction and confidence score
    confidence = model.predict_proba([email_text]).max()

    prediction = y_pred[0]  # 'ham' or 'spam'
    result = f"{prediction.upper()}, Confidence: {confidence * 100:.2f}%"

    return result

