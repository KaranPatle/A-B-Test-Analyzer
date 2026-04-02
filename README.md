# ⚗️ A/B Test Analyzer

A professional-grade A/B testing web app built with Streamlit and SciPy.

## Features
- **4 statistical tests**: Welch's t-test, Mann-Whitney U, Z-test, Chi-square
- **Configurable**: significance level (α), one/two-tailed, custom metric name
- **Visualisations**: KDE distribution, confidence intervals, box plots
- **Actionable output**: plain-English verdict + recommendations
- **Sample datasets**: 4 pre-loaded scenarios to demo immediately
- **CSV upload**: upload your own experiment data

---

## Local Setup

```bash
# 1. Clone or download this folder
cd ab_test_analyzer

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
streamlit run app.py
```

App opens at **http://localhost:8501**

---

## CSV Format

Each CSV should have one numeric column per file:

**variant_a.csv**
```
value
12.3
8.7
15.1
...
```

**variant_b.csv**
```
value
10.2
9.4
11.8
...
```

Or use any CSV with multiple columns — the app lets you pick which column to analyse.

---

## Deploy to Streamlit Community Cloud (Free)

1. Push this folder to a **GitHub repo**
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → select your repo → set `app.py` as the main file
4. Click **Deploy** — you get a public URL in ~2 minutes

Your live URL will be:
```
https://<your-username>-ab-test-analyzer-app-<hash>.streamlit.app
```

---

## Which test to use?

| Scenario | Recommended test |
|---|---|
| Continuous metric (revenue, time, score) | Welch's t-test |
| Non-normal distribution or outliers | Mann-Whitney U |
| Large samples (n > 200) | Z-test |
| Binary outcome (converted: yes/no) | Chi-square |

---

## Project structure

```
ab_test_analyzer/
├── app.py              ← Main Streamlit app
├── requirements.txt    ← Dependencies
└── README.md           ← This file
```
