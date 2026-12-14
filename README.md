<p align="center"> 
# 📧 EMAIL SPAM DETECTION SYSTEM

### Intelligent Message Classification Using Machine Learning
\</p>
<p align="center">   A Python-based desktop application that intelligently classifies email and SMS messages as Spam or Not Spam (Ham) using Natural Language Processing and Machine Learning. \</p>

<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Machine%20Learning-scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white](https://img.shields.io/badge/Machine%20Learning-scikit--learn-F7931E?style=for-the-badge\&logo=scikitlearn\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/GUI-Tkinter-2C5F2D?style=for-the-badge](https://img.shields.io/badge/GUI-Tkinter-2C5F2D?style=for-the-badge)" />   \<img src="[https://img.shields.io/badge/Image%20Processing-Pillow-8A2BE2?style=for-the-badge](https://img.shields.io/badge/Image%20Processing-Pillow-8A2BE2?style=for-the-badge)" /> \</p>

<p align="center">   \<img src="[https://img.shields.io/badge/Algorithm-Multinomial%20Naive%20Bayes-orange?style=flat-square](https://img.shields.io/badge/Algorithm-Multinomial%20Naive%20Bayes-orange?style=flat-square)" />   \<img src="[https://img.shields.io/badge/NLP-TF--IDF-blue?style=flat-square](https://img.shields.io/badge/NLP-TF--IDF-blue?style=flat-square)" />   \<img src="[https://img.shields.io/badge/Platform-Windows-lightgrey?style=flat-square](https://img.shields.io/badge/Platform-Windows-lightgrey?style=flat-square)" />   \<img src="[https://img.shields.io/badge/Interface-Desktop-success?style=flat-square](https://img.shields.io/badge/Interface-Desktop-success?style=flat-square)" /> \</p>

---

## 🚀 Overview

The **Email Spam Detection System** is a machine learning-powered desktop application designed to identify unwanted, suspicious, and promotional messages.

Built using Python, Tkinter, Pillow, and Scikit-learn, the application analyzes message content and predicts whether a given email or SMS belongs to the **Spam** or **Not Spam (Ham)** category.

The system uses Natural Language Processing (NLP), TF-IDF feature extraction, and Multinomial Naive Bayes classification to make predictions based on patterns learned from a labeled training dataset.

With its modern desktop interface, users can enter messages, receive instant predictions, explore dataset information, review model performance, and track prediction history.

### 🎯 Main Objective

To develop an accessible machine learning application that demonstrates how Natural Language Processing can be used to automatically classify unwanted messages.

---

## ✨ Key Features

| Feature                  | Description                                             |
| ------------------------ | ------------------------------------------------------- |
| 📩 Spam Detection        | Classifies messages as Spam or Not Spam                 |
| 🧠 Machine Learning      | Uses Multinomial Naive Bayes                            |
| 🔤 TF-IDF Vectorization  | Converts text into numerical features                   |
| ⚡ Instant Prediction     | Analyzes messages through the desktop interface         |
| 📊 Model Evaluation      | Compares multiple machine learning algorithms           |
| 📈 Performance Dashboard | Displays model evaluation metrics                       |
| 🗂️ Dataset Information  | Provides information about the training dataset         |
| 🕘 Prediction History    | Stores previous predictions automatically               |
| 🎨 Modern GUI            | Desktop interface developed using Tkinter               |
| 🖼️ Custom Icons & Logo  | Generates application assets using Pillow               |
| 🔄 Automatic Training    | Offers model training when saved models are unavailable |

---

## 🛠️ Technology Stack

### Programming Language

- **Python 3.10+**

### GUI Development

- **Tkinter** — Desktop graphical user interface.
- **Pillow (PIL)** — Image processing, application logo, and icons.

### Machine Learning

- **Scikit-learn** — Machine learning algorithms and model evaluation.
- **Multinomial Naive Bayes** — Primary classification algorithm.
- **Logistic Regression** — Comparative model.
- **Support Vector Machine (SVM)** — Comparative model.

### Natural Language Processing

- **TF-IDF Vectorizer** — Text feature extraction.
- **Text Cleaning** — Preprocessing and normalization.
- **NLP Techniques** — Preparing messages for classification.

### Data Processing

- **Pandas** — Dataset loading and cleaning.
- **NumPy** — Numerical operations.

---

## ⚙️ How It Works

The system follows a machine learning pipeline to classify messages.

```text
          INPUT MESSAGE
                |
                ▼
        TEXT PREPROCESSING
                |
                ▼
        TF-IDF VECTORIZATION
                |
                ▼
      TRAINED NAIVE BAYES MODEL
                |
                ▼
         CLASSIFICATION
                |
          ┌─────┴─────┐
          ▼           ▼
        SPAM        NOT SPAM
          |           |
          ▼           ▼
      Prediction   Prediction
        Result       Result
```

### 🔍 Classification Process

**1. Message Input**

The user enters an email or SMS message into the application.

**2. Text Preprocessing**

The message is cleaned and prepared for feature extraction.

**3. TF-IDF Feature Extraction**

The text is converted into numerical features using Term Frequency–Inverse Document Frequency.

**4. Machine Learning Prediction**

The trained Multinomial Naive Bayes model analyzes the extracted features.

**5. Classification Result**

The application displays one of two results:

- 🔴 **SPAM** — The message matches learned spam patterns.
- 🟢 **NOT SPAM (HAM)** — The message matches learned legitimate-message patterns.

---

## ▶️ Run the Application

### Step 1: Train the Machine Learning Model

```bash
python train_model.py
```

### Step 2: Launch the Desktop Application

```bash
python main.py
```

If a trained model is unavailable, the application offers to train one during its first launch.

Application icons and logos are automatically generated using Pillow.

---

## 📁 Project Structure

```text
Email_Spam_Detection/
│
├── assets/
│   ├── logo.png
│   └── icons/
│
├── dataset/
│   └── spam.csv
│
├── models/
│   ├── naive_bayes_model.pkl
│   ├── tfidf_vectorizer.pkl
│   └── metrics.json
│
├── config.py
├── train_model.py
├── make_assets.py
├── main.py
│
├── requirements.txt
├── prediction_history.csv
└── README.md
```

## 📊 Application Modules

The desktop application includes the following modules:

### 🏠 1. Dashboard

Provides an overview of the spam detection application.

### 📩 2. Spam Prediction

Allows users to enter an email or SMS message and classify it as Spam or Not Spam.

### 📚 3. Dataset Information

Displays information about the dataset used for machine learning training.

### 📈 4. Model Performance

Shows evaluation results and model comparison metrics.

### 🕘 5. Prediction History

Maintains a CSV-based record of previous message predictions.

---

## 🔮 Future Improvements

- [ ] Email integration for real-time email classification.
- [ ] Advanced NLP preprocessing.
- [ ] Deep learning-based spam classification.
- [ ] Phishing URL detection.
- [ ] Email attachment analysis.
- [ ] Model retraining with updated datasets.
- [ ] Export prediction reports.
- [ ] Enhanced classification analytics.
- [ ] Improved desktop interface and visualization.

---

## 👨‍💻 Developer

<p align="center">
  <b>Zabir Hasan</b>
  <br />
  Python Developer | Machine Learning Enthusiast
  <br />
  🌐 <a href="https://www.zabirhasan.com">www.zabirhasan.com</a>
</p>

