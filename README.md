![Logo](./public/FFFFFF-1.png)

# 🚀 Slooze Data Engineering Challenge

## 📋 Table of Contents
- [Problem Statement](#-problem-statement)
  - [Part A – Data Collection](#part-a--data-collection)
  - [Part B – Exploratory Data Analysis](#part-b--exploratory-data-analysis)
- [Technical Requirements](#-technical-requirements)
- [Recommended Tools](#-recommended-tools)
- [Project Structure](#-project-structure)
- [Submission Guidelines](#-submission-guidelines)
- [Evaluation Criteria](#-evaluation-criteria)
- [Contact](#-contact)

---

# 📌 Problem Statement

## Part A – Data Collection: Crawler/Scraper/Data Collection Implementation

Your task is to design and implement a **data gathering application** capable of extracting relevant information from [IndiaMART](https://www.indiamart.com), [AliBaba](https://www.alibaba.com/), or similar B2B marketplaces. You are expected to:

### 🎯 Requirements:
- Identify and target **2-3 meaningful product categories** (e.g., industrial machinery, electronics, textiles, etc.)
- Extract **minimum 10 data points** per product including:
  - Product name/title
  - Price
  - Supplier/company name
  - Location
  - Product description
  - Images URLs
  - Specifications
  - Minimum order quantity
  - Rating/reviews
  - Contact information
- Collect **at least 500 products** per category
- Build a custom web crawler, use a third-party scraping tool, or integrate AI-powered data extraction — **you are free to choose the best approach** for your solution
- Ensure that the application respects target site structures and avoids being blocked or rate-limited
- Implement proper error handling and retry mechanisms

### ✅ Evaluation Criteria:
- **Effectiveness and robustness** of the crawler/data collector (40%)
- **Code quality**, modularity, and maintainability (20%)
- **Clean, structured, and relevant** data output (JSON/CSV/etc.) (20%)
- **Error handling** and logging implementation (10%)
- **Rate limiting** and ethical scraping practices (10%)


---

## Part B – Exploratory Data Analysis (EDA)

After collecting the data, perform an **exploratory data analysis** to uncover meaningful insights. This may include:

### 📊 Required Analysis:
- Summary statistics of the dataset (counts, distributions, trends)
- Price analysis by category and region
- Supplier geographic distribution patterns
- Product keyword frequency analysis
- Correlation analysis between price and other attributes
- Data quality assessment and missing value analysis
- Time-based trends (if timestamp data available)
- Outlier detection and anomaly identification

### ✅ Evaluation Criteria:
- 📊 Visualizations and charts (minimum 5 different chart types) (40%)
- 🧠 Insights or hypotheses based on your findings (30%)
- 📈 Statistical rigor and methodology (20%)
- 📝 Documentation of analysis process (10%)

---

## 🛠️ Technical Requirements

### Environment:
- Python 3.8+
- All dependencies listed in requirements.txt
- Code should run on Windows/Linux/macOS

### Deliverables:
- Source code with proper documentation
- requirements.txt file
- Raw collected data files
- Processed/cleaned data files
- EDA notebook or script
- Visualization outputs
- README with setup instructions

---

## 📤 Submission Guidelines

### Required Files:
```
project-root/
├── README.md
├── requirements.txt
├── src/
│   ├── crawler/
│   ├── data_processing/
│   └── eda/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
├── visualizations/
└── tests/
```

### Submission Format:
- Upload your code (crawling, ETL, EDA and similar others) to GitHub or share as zip file
- Include comprehensive instructions to run the code locally
- Add sample output files for verification
- Include any configuration files needed

> 💡 **Tip:** Creativity in your data gathering approach and depth in your analysis will be rewarded. Think of this as a mini end-to-end data engineering + analysis challenge.

---

## 🛠️ Recommended Tools

### For Web Scraping:
- **BeautifulSoup4** + **requests** (simple scraping)
- **Scrapy** (advanced crawling framework)
- **Selenium** (JavaScript-heavy sites)
- **Playwright** (modern browser automation)

### For Data Processing:
- **pandas** (data manipulation)
- **numpy** (numerical operations)
- **requests** (HTTP handling)

### For EDA & Visualization:
- **matplotlib** + **seaborn** (static plots)
- **plotly** (interactive visualizations)
- **jupyter** (notebook environment)

### For Rate Limiting:
- Implement delays between requests (2-5 seconds)
- Use rotating proxies if needed
- Respect robots.txt files
- Use proper User-Agent headers

---

## 📞 Contact

Reach out to **[careers@slooze.xyz](mailto:careers@slooze.xyz)** to:
- Submit your solutions
- Ask questions about the challenge
- Request clarification on requirements

### Expected Timeline:
- **Estimated effort**: 15-20 hours
- **Recommended completion**: Within 7 days

---

## © Copyright Notice

**© Slooze. All Rights Reserved.**

Please do not share or distribute this material outside the intended evaluation process.  
For queries, contact us at **careers@slooze.xyz**

---

## 🏆 Evaluation Criteria Summary

| Component | Weight | Key Focus Areas |
|-----------|--------|----------------|
| **Data Collection** | 40% | Robustness, data quality, ethical scraping |
| **Code Quality** | 20% | Modularity, documentation, maintainability |
| **EDA & Insights** | 30% | Statistical rigor, visualization quality, insights |
| **Documentation** | 10% | README quality, setup instructions, code comments |

