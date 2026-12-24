<div align="center">

# 🎮 Did the Update Keep Players Around Longer?

**A mobile game A/B test that uses bootstrapping to separate real effects from random noise**

![Python](https://img.shields.io/badge/Python-391463?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2d936c?style=for-the-badge&logo=flask&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-3a0842?style=for-the-badge&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5fad41?style=for-the-badge&logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-bfae48?style=for-the-badge)

[Question](#-the-question) · [Features](#-features) · [Quick start](#-quick-start) · [Method](#-method) · [Data](#-data) · [Structure](#-project-structure)

</div>

---

## ❓ The question

A game gets an update. **Version A** is the old game and **Version B** is the updated one. Did B keep more players, or did it just get lucky?

> [!NOTE]
> The main measure is **day-7 retention**, with day-1 as a second measure. Both were chosen before looking at results.

```mermaid
flowchart LR
    I[Import CSV or Excel] --> C[Check data and split] --> R[Calculate retention] --> B[Bootstrap 10,000 times] --> V{Verdict}
    V --> K[Keep]
    V --> D[Drop]
    V --> M[Collect more data]
```

## ✨ Features

| | Feature | What you get |
|:-:|---|---|
| 📥 | Import | Starts empty until you add a `.csv` or `.xlsx` file |
| 🧪 | Checks | Missing columns, duplicate players, uneven groups |
| 🎲 | Bootstrap | 95% interval for B minus A |
| 🔁 | A/A test | Shows what pure noise looks like |
| 📊 | 13 chart types | Bar, line, pie, scatter, histogram, box, heatmap, area, waterfall, funnel, radar, treemap, map |
| 📤 | Export | Download the results as CSV |

## 🚀 Quick start

```bash
git clone <your-repo-url>
cd <your-repo-folder>
py -m pip install -r requirements.txt
```

| Flask dashboard | Streamlit dashboard |
|---|---|
| `py flask_app.py` | `py -m streamlit run app.py` |
| Open `http://127.0.0.1:5000` | Opens in your browser |

> [!TIP]
> On macOS or Linux, type `python3` instead of `py`. Then import `real_difference.xlsx` to try it.

## 🔬 Method

1. Check that the two groups are close to a 50/50 split.
2. Calculate retention for A and B.
3. Resample each group with replacement 10,000 times, recording B minus A.
4. Take the middle 95% of those differences.

The smallest gain that matters defaults to **1 percentage point**.

| Verdict | Rule |
|---|---|
| 🟢 **Keep the update** | Interval is above zero and the gain is at least the minimum |
| 🔴 **Drop the update** | The whole interval is below the minimum |
| 🟡 **Collect more data** | Anything else |

> [!IMPORTANT]
> The dashboard holds the decision if the group split is far from 50/50.

### Sample results (day 7)

| File | B minus A | 95% interval | Verdict |
|---|---|---|---|
| `real_difference` | +2.96 points | +1.40 to +4.53 | 🟢 Keep |
| `no_difference` | +0.49 points | −1.04 to +2.00 | 🟡 Collect more data |
| `missing_column` | n/a | n/a | ⛔ Rejected |

## 🗂 Data

| Column | Required | Meaning |
|---|:-:|---|
| `player_id` | ✅ | Unique player |
| `version` | ✅ | `A` or `B` |
| `retention_1`, `retention_7` | ✅ | 1 if the player returned, 0 if not |
| `retention_3`, `retention_14` | ➖ | Extra points on the retention curve |
| `install_date`, `country`, `device`, `channel` | ➖ | Cohort charts (country as a 3-letter code) |
| `sessions`, `minutes`, `level` | ➖ | Engagement charts |

> [!WARNING]
> All included data is **made up**. It shows how the method works, not how any real game performed.

The Cookie Cats A/B test dataset on Kaggle also imports (`gate_30` = A, `gate_40` = B). Check its license before uploading it anywhere.

## 📁 Project structure

```text
├── data_generator.py      makes sample players
├── ab_test.py             checks, retention, bootstrap
├── app.py                 Streamlit dashboard
├── flask_app.py           Flask dashboard
├── templates/index.html   Flask page
├── .streamlit/config.toml Streamlit theme
└── requirements.txt
```

## 🎨 Palette

![bfae48](https://img.shields.io/badge/%20-bfae48-bfae48?style=for-the-badge)
![5fad41](https://img.shields.io/badge/%20-5fad41-5fad41?style=for-the-badge)
![2d936c](https://img.shields.io/badge/%20-2d936c-2d936c?style=for-the-badge)
![391463](https://img.shields.io/badge/%20-391463-391463?style=for-the-badge)
![3a0842](https://img.shields.io/badge/%20-3a0842-3a0842?style=for-the-badge)

## Interface

<img width="1366" height="768" alt="Screenshot (302)" src="https://github.com/user-attachments/assets/ee5fa7f3-3fca-499a-b6f3-9b6deca372f7" />
<img width="1366" height="768" alt="Screenshot (303)" src="https://github.com/user-attachments/assets/a1f72d8a-23ce-4bbd-8885-fbb7d8a73378" />
<img width="1366" height="768" alt="Screenshot (304)" src="https://github.com/user-attachments/assets/f496c434-0f21-4d3c-86e2-23a83df24934" />
<img width="1366" height="768" alt="Screenshot (305)" src="https://github.com/user-attachments/assets/cd860a2b-b463-4ece-ab6c-98c8ea685974" />
<img width="1366" height="768" alt="Screenshot (306)" src="https://github.com/user-attachments/assets/50ef1948-1a37-486c-b310-4643b030d31a" />
<img width="1366" height="768" alt="Screenshot (307)" src="https://github.com/user-attachments/assets/0007e1ce-31c0-48b7-92da-67739aee82a5" />
<img width="1366" height="768" alt="Screenshot (308)" src="https://github.com/user-attachments/assets/b1698b00-e26d-4d78-b8fd-1b9fa7b4661c" />


---

<div align="center">

Made by **Crystelle Villanueva** · [MIT License](LICENSE)

</div>
