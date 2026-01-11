# 🎯 Multi-Touch Attribution (MTA) & ROAS Optimizer

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.25%2B-FF4B4B)
![Status](https://img.shields.io/badge/Status-Prototype-success)

## 📖 Project Overview

In the rewarded-ad ecosystem, user journeys are non-linear and complex. A typical user might discover an app via a **Rewarded Video**, engage later through a **Push Notification**, and finally convert via an **In-Game Task**.

Traditional **Last-Touch Attribution** models are biased: they assign 100% of the credit to the final interaction (the Task), ignoring the upper-funnel interactions that actually drove the user into the pipeline. This leads to inefficient ad spend and inflated CAC (Customer Acquisition Cost).

This project implements a **Shapley Value (Cooperative Game Theory)** model to fairly distribute credit among all touchpoints based on their marginal contribution to the conversion probability. The result is a "ROAS Optimizer" that recommends budget shifts to maximize efficiency.

---

## 🏗️ System Architecture

The project follows a modular pipeline design, separating data simulation, algorithmic modeling, and UI presentation.

```mermaid
graph LR
    A[gen_data.py] -->|Generates Synthetic Journeys| B(data/journeys.csv)
    B --> C{mta_model.py}
    C -->|Logic: Last-Touch| D[Baseline Metrics]
    C -->|Logic: Shapley Value| E[Marginal Contribution]
    D & E --> F[app.py / Streamlit UI]
    F --> G[Visualization & ROAS Recs]
```

## 📊 Dashboard & Results Analysis
![Dashboard](Screenshot.png)

The dashboard visualizes the discrepancy between the "naive" baseline (Last-Touch) and the "optimized" model (Shapley Value).

### 1. Attribution Credit Distribution (Bar Chart)
This visualization highlights the **Credit Shift**—the difference in perceived value between the two models.

* **Grey Bars (Last-Touch):** Represent the biased view. Notice how *In-Game Task* is credited with nearly 30% of conversions simply because it is the final step.
* **Green Bars (Shapley Value):** Represent the true algorithmic value. *Rewarded Video* jumps from ~30% to over 45%. This indicates it is a powerful "assisting" channel that initiates high-intent journeys, even if it doesn't close them.

### 2. ROAS Optimization Recommendations (Table)
The system translates the mathematical findings into business actions:

* **Under-Valued (Scale):** Channels where Shapley > Last-Touch (e.g., *Rewarded Video*).
    * **Insight:** These channels are doing the heavy lifting but getting no credit.
    * **Action:** Increase budget here to acquire users earlier in the funnel at a lower CPM.

* **Over-Valued (Cut):** Channels where Last-Touch > Shapley (e.g., *Push Notification*, *Social Ad*).
    * **Insight:** You are paying full price for users who were likely already converted by previous steps.
    * **Action:** Reduce spend or lower bid caps to improve overall ROAS.

---

## 🧠 Technical Methodology

### Why Shapley Value?
We treat marketing channels as players in a cooperative game where the "payoff" is the total conversion value. The Shapley value provides the only unique distribution of value that satisfies the axioms of efficiency, symmetry, and linearity.

The formula used for the Shapley value of channel $i$ is:

$$\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|! (|N|-|S|-1)!}{|N|!} (v(S \cup \{i\}) - v(S))$$

Where:
* $N$ is the set of all channels.
* $S$ is a coalition (subset) of channels excluding $i$.
* $v(S)$ is the characteristic function (conversion volume/rate) of coalition $S$.
* $v(S \cup \{i\}) - v(S)$ is the **marginal contribution** of channel $i$ to coalition $S$.

### Last-Touch Baseline
For comparison, we use a standard conditional probability model:

$$P(Conversion | Channel_X = Last Interaction)$$