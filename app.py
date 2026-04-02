import streamlit as st
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch
import warnings
warnings.filterwarnings('ignore')

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="A/B Test Analyzer",
    page_icon="⚗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@400;600;700;800&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
}
.main { background: #0d0d0f; }
.block-container { padding: 2rem 2.5rem 2rem; max-width: 1200px; }

/* Hide default Streamlit elements */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #111114;
    border-right: 1px solid #222228;
}
section[data-testid="stSidebar"] .block-container { padding: 1.5rem 1rem; }

/* Header banner */
.app-header {
    background: linear-gradient(135deg, #0d0d0f 0%, #161620 100%);
    border: 1px solid #222228;
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.app-header::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 200px; height: 200px;
    background: radial-gradient(circle, rgba(100,220,140,0.08) 0%, transparent 70%);
    border-radius: 50%;
}
.app-header h1 {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 2rem;
    color: #f0f0f2;
    margin: 0 0 0.3rem;
    letter-spacing: -0.02em;
}
.app-header p {
    color: #666672;
    font-size: 0.9rem;
    margin: 0;
    font-family: 'DM Mono', monospace;
}

/* Metric cards */
.metric-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 1.5rem; }
.metric-card {
    background: #111114;
    border: 1px solid #222228;
    border-radius: 12px;
    padding: 1rem 1.2rem;
}
.metric-card .label {
    font-size: 0.7rem;
    font-family: 'DM Mono', monospace;
    color: #555560;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.4rem;
}
.metric-card .value {
    font-size: 1.6rem;
    font-weight: 700;
    color: #f0f0f2;
    line-height: 1;
}
.metric-card .sub {
    font-size: 0.75rem;
    color: #555560;
    font-family: 'DM Mono', monospace;
    margin-top: 0.3rem;
}
.metric-card.highlight { border-color: #64dc8c; }
.metric-card.highlight .value { color: #64dc8c; }
.metric-card.danger .value { color: #ff6b6b; }
.metric-card.warn .value { color: #ffc94d; }

/* Verdict banner */
.verdict {
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 1rem;
}
.verdict.significant {
    background: rgba(100, 220, 140, 0.08);
    border: 1px solid rgba(100, 220, 140, 0.3);
}
.verdict.not-significant {
    background: rgba(255, 107, 107, 0.08);
    border: 1px solid rgba(255, 107, 107, 0.3);
}
.verdict.borderline {
    background: rgba(255, 201, 77, 0.08);
    border: 1px solid rgba(255, 201, 77, 0.3);
}
.verdict-icon { font-size: 1.8rem; }
.verdict-text h3 {
    margin: 0 0 0.2rem;
    font-size: 1rem;
    font-weight: 700;
    color: #f0f0f2;
}
.verdict-text p { margin: 0; font-size: 0.85rem; color: #888892; font-family: 'DM Mono', monospace; }

/* Section labels */
.section-label {
    font-size: 0.7rem;
    font-family: 'DM Mono', monospace;
    color: #444450;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.8rem;
    border-bottom: 1px solid #1a1a22;
    padding-bottom: 0.5rem;
}

/* Recommendation box */
.rec-box {
    background: #111114;
    border: 1px solid #222228;
    border-left: 3px solid #64dc8c;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.2rem;
    margin-top: 1rem;
}
.rec-box h4 { color: #64dc8c; font-size: 0.8rem; font-family: 'DM Mono', monospace; text-transform: uppercase; letter-spacing: 0.08em; margin: 0 0 0.5rem; }
.rec-box ul { margin: 0; padding-left: 1.2rem; color: #aaaabc; font-size: 0.88rem; line-height: 1.7; }

/* Streamlit widget overrides */
.stSelectbox label, .stSlider label, .stNumberInput label, .stFileUploader label {
    color: #888892 !important;
    font-size: 0.78rem !important;
    font-family: 'DM Mono', monospace !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.stButton > button {
    background: #64dc8c !important;
    color: #0d0d0f !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.6rem 1.5rem !important;
    width: 100%;
}
.stButton > button:hover { background: #4ec876 !important; }

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    background: #111114;
    border-radius: 10px;
    padding: 4px;
    gap: 2px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #555560;
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    border-radius: 7px;
    padding: 6px 14px;
}
.stTabs [aria-selected="true"] {
    background: #1a1a22 !important;
    color: #f0f0f2 !important;
}

/* DataFrame */
.stDataFrame { border-radius: 10px; overflow: hidden; }

/* Info/warning boxes */
.stInfo, .stWarning, .stSuccess, .stError {
    border-radius: 10px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
}
</style>
""", unsafe_allow_html=True)

# ── Helper functions ──────────────────────────────────────────────────────────

def compute_stats(data_a, data_b):
    """Compute descriptive stats for both groups."""
    def desc(d):
        return {
            "n": len(d),
            "mean": np.mean(d),
            "std": np.std(d, ddof=1),
            "median": np.median(d),
            "min": np.min(d),
            "max": np.max(d),
            "sem": stats.sem(d),
        }
    return desc(data_a), desc(data_b)


def run_ttest(data_a, data_b, alpha, tails):
    alt = {"Two-tailed": "two-sided", "One-tailed (A > B)": "greater", "One-tailed (B > A)": "less"}[tails]
    t_stat, p_val = stats.ttest_ind(data_a, data_b, equal_var=False, alternative=alt)
    df_val = len(data_a) + len(data_b) - 2
    return {"test": "Welch's t-test", "stat": t_stat, "stat_label": "t-statistic",
            "p_value": p_val, "df": df_val, "alpha": alpha, "significant": p_val < alpha}


def run_mannwhitney(data_a, data_b, alpha, tails):
    alt = {"Two-tailed": "two-sided", "One-tailed (A > B)": "greater", "One-tailed (B > A)": "less"}[tails]
    u_stat, p_val = stats.mannwhitneyu(data_a, data_b, alternative=alt)
    return {"test": "Mann-Whitney U test", "stat": u_stat, "stat_label": "U-statistic",
            "p_value": p_val, "df": None, "alpha": alpha, "significant": p_val < alpha}


def run_ztest(data_a, data_b, alpha, tails):
    from scipy.stats import norm
    n_a, n_b = len(data_a), len(data_b)
    mean_a, mean_b = np.mean(data_a), np.mean(data_b)
    std_a, std_b = np.std(data_a, ddof=1), np.std(data_b, ddof=1)
    se = np.sqrt(std_a**2 / n_a + std_b**2 / n_b)
    z_stat = (mean_a - mean_b) / se
    if tails == "Two-tailed":
        p_val = 2 * (1 - norm.cdf(abs(z_stat)))
    elif tails == "One-tailed (A > B)":
        p_val = 1 - norm.cdf(z_stat)
    else:
        p_val = norm.cdf(z_stat)
    return {"test": "Z-test", "stat": z_stat, "stat_label": "Z-statistic",
            "p_value": p_val, "df": None, "alpha": alpha, "significant": p_val < alpha}


def run_chisquare(data_a, data_b, alpha):
    """For binary/proportion data."""
    c_a = np.sum(data_a > 0); n_a = len(data_a)
    c_b = np.sum(data_b > 0); n_b = len(data_b)
    obs = np.array([[c_a, n_a - c_a], [c_b, n_b - c_b]])
    chi2, p_val, dof, _ = stats.chi2_contingency(obs, correction=False)
    return {"test": "Chi-square test", "stat": chi2, "stat_label": "χ² statistic",
            "p_value": p_val, "df": dof, "alpha": alpha, "significant": p_val < alpha,
            "rate_a": c_a / n_a, "rate_b": c_b / n_b}


def cohens_d(data_a, data_b):
    n_a, n_b = len(data_a), len(data_b)
    pooled_std = np.sqrt(((n_a - 1) * np.std(data_a, ddof=1)**2 +
                          (n_b - 1) * np.std(data_b, ddof=1)**2) / (n_a + n_b - 2))
    return (np.mean(data_a) - np.mean(data_b)) / pooled_std if pooled_std > 0 else 0


def confidence_interval(data, alpha):
    n = len(data)
    mean = np.mean(data)
    se = stats.sem(data)
    ci = stats.t.interval(1 - alpha, df=n - 1, loc=mean, scale=se)
    return ci


def relative_lift(mean_a, mean_b):
    if mean_b == 0:
        return 0
    return (mean_a - mean_b) / abs(mean_b) * 100


def verdict_text(result, mean_a, mean_b, metric_name):
    lift = relative_lift(mean_a, mean_b)
    p = result["p_value"]
    alpha = result["alpha"]

    if result["significant"]:
        direction = "A outperforms B" if mean_a > mean_b else "B outperforms A"
        winner = "Variant A" if mean_a > mean_b else "Variant B"
        return {
            "cls": "significant",
            "icon": "✅",
            "title": f"Statistically significant — {direction}",
            "body": f"p={p:.4f} < α={alpha} | {winner} shows {abs(lift):.1f}% {'higher' if mean_a > mean_b else 'lower'} {metric_name}",
            "recommendation": [
                f"<b>Ship {winner}</b> — the result is statistically significant at your chosen α level.",
                f"Effect size ({abs(lift):.1f}% lift) should also be evaluated for practical significance.",
                "Verify the test ran for a full business cycle to avoid novelty effects.",
                "Document this test and the winning variant for future reference."
            ]
        }
    elif p < alpha * 2:
        return {
            "cls": "borderline",
            "icon": "⚠️",
            "title": "Borderline — inconclusive result",
            "body": f"p={p:.4f} near α={alpha} | Observed lift {abs(lift):.1f}% — more data recommended",
            "recommendation": [
                "Do not ship based on this result alone — the evidence is too weak.",
                "Increase sample size by running the test longer (aim for 2–4× more data).",
                "Re-evaluate after collecting more data — the trend may clarify.",
                "Consider reducing noise in the metric by using a more targeted user segment."
            ]
        }
    else:
        return {
            "cls": "not-significant",
            "icon": "❌",
            "title": "Not significant — no detectable effect",
            "body": f"p={p:.4f} > α={alpha} | Observed lift {abs(lift):.1f}% is within noise",
            "recommendation": [
                "No sufficient evidence to prefer one variant over the other.",
                "Consider if the change you tested was large enough to produce a detectable effect.",
                "Review your minimum detectable effect (MDE) — it may need recalibrating.",
                "Iterate on the hypothesis and design a new test with a stronger intervention."
            ]
        }


# ── Plot functions ────────────────────────────────────────────────────────────

def set_dark_style():
    plt.rcParams.update({
        'figure.facecolor': '#111114',
        'axes.facecolor': '#111114',
        'axes.edgecolor': '#222228',
        'axes.labelcolor': '#888892',
        'axes.titlecolor': '#f0f0f2',
        'xtick.color': '#555560',
        'ytick.color': '#555560',
        'grid.color': '#1e1e28',
        'grid.linewidth': 0.5,
        'text.color': '#888892',
        'font.family': 'monospace',
    })


def plot_distributions(data_a, data_b, metric_name):
    set_dark_style()
    fig, ax = plt.subplots(figsize=(8, 3.5))

    col_a = '#64dc8c'
    col_b = '#6b8cff'

    # KDE curves
    from scipy.stats import gaussian_kde
    x_min = min(np.min(data_a), np.min(data_b))
    x_max = max(np.max(data_a), np.max(data_b))
    x = np.linspace(x_min - (x_max - x_min) * 0.1, x_max + (x_max - x_min) * 0.1, 500)

    for data, col, label in [(data_a, col_a, 'Variant A'), (data_b, col_b, 'Variant B')]:
        kde = gaussian_kde(data, bw_method='scott')
        y = kde(x)
        ax.fill_between(x, y, alpha=0.15, color=col)
        ax.plot(x, y, color=col, linewidth=2, label=label)
        ax.axvline(np.mean(data), color=col, linewidth=1.2, linestyle='--', alpha=0.7)

    ax.set_xlabel(metric_name, fontsize=10)
    ax.set_ylabel('Density', fontsize=10)
    ax.legend(framealpha=0, fontsize=10)
    ax.grid(True, axis='y', alpha=0.4)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    fig.tight_layout()
    return fig


def plot_ci(stat_a, stat_b, ci_a, ci_b):
    set_dark_style()
    fig, ax = plt.subplots(figsize=(8, 2.8))

    col_a = '#64dc8c'
    col_b = '#6b8cff'

    for i, (mean, ci, col, label) in enumerate([(stat_a['mean'], ci_a, col_a, 'Variant A'),
                                                  (stat_b['mean'], ci_b, col_b, 'Variant B')]):
        y = 1 - i * 0.6
        ax.plot([ci[0], ci[1]], [y, y], color=col, linewidth=2.5, solid_capstyle='round')
        ax.plot([ci[0], ci[0]], [y - 0.07, y + 0.07], color=col, linewidth=2)
        ax.plot([ci[1], ci[1]], [y - 0.07, y + 0.07], color=col, linewidth=2)
        ax.scatter([mean], [y], color=col, s=60, zorder=5)
        ax.text(mean, y + 0.12, f'{mean:.3f}', ha='center', fontsize=9, color=col)
        ax.text(ci[0] - (ci[1] - ci[0]) * 0.02, y, label, ha='right', va='center', fontsize=9, color=col)

    ax.set_ylim(-0.3, 1.4)
    ax.set_xlabel('Mean ± CI', fontsize=10)
    ax.yaxis.set_visible(False)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.grid(True, axis='x', alpha=0.4)
    fig.tight_layout()
    return fig


def plot_boxplot(data_a, data_b):
    set_dark_style()
    fig, ax = plt.subplots(figsize=(8, 3.2))

    col_a = '#64dc8c'
    col_b = '#6b8cff'

    bp = ax.boxplot([data_a, data_b], patch_artist=True, vert=False,
                    widths=0.45, medianprops=dict(linewidth=0),
                    whiskerprops=dict(linewidth=1.2),
                    capprops=dict(linewidth=1.2),
                    flierprops=dict(marker='o', markersize=3, alpha=0.4))

    for patch, col in zip(bp['boxes'], [col_a, col_b]):
        patch.set_facecolor(col)
        patch.set_alpha(0.25)
        patch.set_edgecolor(col)

    for whisker, col in zip(bp['whiskers'], [col_a, col_a, col_b, col_b]):
        whisker.set_color(col)
    for cap, col in zip(bp['caps'], [col_a, col_a, col_b, col_b]):
        cap.set_color(col)

    # Draw median manually
    for i, (data, col) in enumerate([(data_a, col_a), (data_b, col_b)]):
        med = np.median(data)
        ax.plot([med], [i + 1], 'o', color=col, markersize=7, zorder=5)

    ax.set_yticks([1, 2])
    ax.set_yticklabels(['Variant A', 'Variant B'], fontsize=10)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.grid(True, axis='x', alpha=0.4)
    fig.tight_layout()
    return fig


# ── Sample data generators ────────────────────────────────────────────────────

def generate_sample_data(scenario):
    np.random.seed(42)
    if scenario == "Conversion Rate (significant)":
        a = np.random.choice([0, 1], size=1000, p=[0.88, 0.12])
        b = np.random.choice([0, 1], size=950, p=[0.82, 0.18])
    elif scenario == "Revenue per User (no effect)":
        a = np.random.lognormal(mean=3.5, sigma=1.2, size=800)
        b = np.random.lognormal(mean=3.52, sigma=1.2, size=820)
    elif scenario == "Session Duration (borderline)":
        a = np.random.normal(loc=245, scale=80, size=600)
        b = np.random.normal(loc=258, scale=82, size=590)
    elif scenario == "Click-Through Rate":
        a = np.random.choice([0, 1], size=1200, p=[0.95, 0.05])
        b = np.random.choice([0, 1], size=1100, p=[0.93, 0.07])
    return pd.DataFrame({'value_a': pd.Series(a), 'value_b': pd.Series(b)})


# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("<div style='font-family: DM Mono, monospace; font-size: 0.7rem; color: #444450; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 1rem;'>Configuration</div>", unsafe_allow_html=True)

    data_source = st.radio("Data source", ["Upload CSV", "Use sample data"], label_visibility="visible")

    st.divider()

    metric_name = st.text_input("Metric name", value="Conversion Rate", placeholder="e.g. Revenue, CTR")

    test_type = st.selectbox("Statistical test", [
        "Welch's t-test (continuous)",
        "Mann-Whitney U (non-parametric)",
        "Z-test (large samples)",
        "Chi-square (binary/proportions)"
    ])

    alpha = st.select_slider("Significance level (α)", options=[0.01, 0.05, 0.10], value=0.05)
    tails = st.selectbox("Hypothesis direction", ["Two-tailed", "One-tailed (A > B)", "One-tailed (B > A)"])

    st.divider()
    st.markdown("<div style='font-family: DM Mono, monospace; font-size: 0.65rem; color: #333340;'>A/B Test Analyzer · Built with Streamlit + SciPy</div>", unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="app-header">
  <h1>⚗️ A/B Test Analyzer</h1>
  <p>Statistical significance testing · Effect size · Confidence intervals · Actionable recommendations</p>
</div>
""", unsafe_allow_html=True)


# ── Data loading ──────────────────────────────────────────────────────────────

data_a, data_b = None, None

if data_source == "Upload CSV":
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div class='section-label'>Variant A</div>", unsafe_allow_html=True)
        file_a = st.file_uploader("Upload CSV for Variant A", type=["csv"], key="file_a")
    with col2:
        st.markdown("<div class='section-label'>Variant B</div>", unsafe_allow_html=True)
        file_b = st.file_uploader("Upload CSV for Variant B", type=["csv"], key="file_b")

    if file_a and file_b:
        df_a = pd.read_csv(file_a)
        df_b = pd.read_csv(file_b)

        col1, col2 = st.columns(2)
        with col1:
            col_a = st.selectbox("Select column (A)", df_a.select_dtypes(include=np.number).columns.tolist())
        with col2:
            col_b = st.selectbox("Select column (B)", df_b.select_dtypes(include=np.number).columns.tolist())

        data_a = df_a[col_a].dropna().values
        data_b = df_b[col_b].dropna().values

else:
    scenario = st.selectbox("Choose a scenario", [
        "Conversion Rate (significant)",
        "Revenue per User (no effect)",
        "Session Duration (borderline)",
        "Click-Through Rate"
    ])
    df_sample = generate_sample_data(scenario)
    data_a = df_sample['value_a'].dropna().values
    data_b = df_sample['value_b'].dropna().values
    st.info(f"📊 Loaded sample dataset: **{scenario}**  |  A: {len(data_a):,} rows · B: {len(data_b):,} rows")


# ── Analysis ──────────────────────────────────────────────────────────────────

if data_a is not None and data_b is not None and len(data_a) > 1 and len(data_b) > 1:

    stat_a, stat_b = compute_stats(data_a, data_b)
    ci_a = confidence_interval(data_a, alpha)
    ci_b = confidence_interval(data_b, alpha)
    d = cohens_d(data_a, data_b)
    lift = relative_lift(stat_a['mean'], stat_b['mean'])

    # Run selected test
    if "t-test" in test_type:
        result = run_ttest(data_a, data_b, alpha, tails)
    elif "Mann-Whitney" in test_type:
        result = run_mannwhitney(data_a, data_b, alpha, tails)
    elif "Z-test" in test_type:
        result = run_ztest(data_a, data_b, alpha, tails)
    else:
        result = run_chisquare(data_a, data_b, alpha)

    verd = verdict_text(result, stat_a['mean'], stat_b['mean'], metric_name)

    # ── Metric cards ──
    st.markdown(f"""
    <div class="metric-grid">
      <div class="metric-card {'highlight' if verd['cls']=='significant' else 'warn' if verd['cls']=='borderline' else 'danger'}">
        <div class="label">p-value</div>
        <div class="value">{result['p_value']:.4f}</div>
        <div class="sub">α = {alpha}</div>
      </div>
      <div class="metric-card">
        <div class="label">Relative lift</div>
        <div class="value">{'+' if lift > 0 else ''}{lift:.1f}%</div>
        <div class="sub">A vs B</div>
      </div>
      <div class="metric-card">
        <div class="label">Cohen's d</div>
        <div class="value">{abs(d):.3f}</div>
        <div class="sub">{'small' if abs(d)<0.2 else 'medium' if abs(d)<0.5 else 'large'} effect</div>
      </div>
      <div class="metric-card">
        <div class="label">{result['stat_label']}</div>
        <div class="value">{result['stat']:.3f}</div>
        <div class="sub">{result['test']}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Verdict ──
    recs_html = "".join(f"<li>{r}</li>" for r in verd['recommendation'])
    st.markdown(f"""
    <div class="verdict {verd['cls']}">
      <div class="verdict-icon">{verd['icon']}</div>
      <div class="verdict-text">
        <h3>{verd['title']}</h3>
        <p>{verd['body']}</p>
      </div>
    </div>
    <div class="rec-box">
      <h4>Recommendation</h4>
      <ul>{recs_html}</ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ──
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Distribution", "📏 Confidence Intervals", "📦 Box Plot", "📋 Raw Stats"])

    with tab1:
        st.markdown("<div class='section-label'>KDE distribution — Variant A vs B</div>", unsafe_allow_html=True)
        st.pyplot(plot_distributions(data_a, data_b, metric_name), use_container_width=True)

    with tab2:
        st.markdown(f"<div class='section-label'>Mean ± {int((1-alpha)*100)}% confidence interval</div>", unsafe_allow_html=True)
        st.pyplot(plot_ci(stat_a, stat_b, ci_a, ci_b), use_container_width=True)

    with tab3:
        st.markdown("<div class='section-label'>Interquartile range + median</div>", unsafe_allow_html=True)
        st.pyplot(plot_boxplot(data_a, data_b), use_container_width=True)

    with tab4:
        st.markdown("<div class='section-label'>Descriptive statistics</div>", unsafe_allow_html=True)
        summary_df = pd.DataFrame({
            "Metric": ["Sample size (n)", "Mean", "Median", "Std deviation", "Std error", "Min", "Max",
                       f"CI lower ({int((1-alpha)*100)}%)", f"CI upper ({int((1-alpha)*100)}%)"],
            "Variant A": [
                f"{stat_a['n']:,}", f"{stat_a['mean']:.4f}", f"{stat_a['median']:.4f}",
                f"{stat_a['std']:.4f}", f"{stat_a['sem']:.4f}", f"{stat_a['min']:.4f}", f"{stat_a['max']:.4f}",
                f"{ci_a[0]:.4f}", f"{ci_a[1]:.4f}"
            ],
            "Variant B": [
                f"{stat_b['n']:,}", f"{stat_b['mean']:.4f}", f"{stat_b['median']:.4f}",
                f"{stat_b['std']:.4f}", f"{stat_b['sem']:.4f}", f"{stat_b['min']:.4f}", f"{stat_b['max']:.4f}",
                f"{ci_b[0]:.4f}", f"{ci_b[1]:.4f}"
            ]
        })
        st.dataframe(summary_df, use_container_width=True, hide_index=True)

else:
    st.markdown("""
    <div style='background:#111114;border:1px dashed #222228;border-radius:12px;padding:3rem;text-align:center;'>
      <div style='font-size:2rem;margin-bottom:1rem;'>⚗️</div>
      <div style='color:#555560;font-family:DM Mono,monospace;font-size:0.85rem;'>Upload CSVs or select a sample dataset to begin analysis</div>
    </div>
    """, unsafe_allow_html=True)
