<picture><source media="(max-width: 640px)" srcset="assets/hero-mobile.svg"><img src="assets/hero.svg" width="100%" alt="Ariel Núñez Valencia. I design and build AI systems that turn messy input into a decision you can check."></picture>

I'm a final-year Artificial Intelligence & Data Science student at UAX Madrid, graduating in June 2027. I build AI agents and ML services, and I care as much about why a system is designed a certain way as about the code. Healthcare is the field I'm most drawn to.

**Now:** interning at Samaipata, a venture capital firm, until January 2027. I work on AI agents in production, the evals that check them, and BigQuery and Supabase pipelines.

**Next:** I'm looking for an internship from February 2027 in AI engineering or AI solutions, anywhere in the EU. Long term, I want to work between the technical side and the people who need the solution.

<a href="https://linkedin.com/in/ariel-nunez-valencia"><img src="assets/btn-linkedin.svg" height="40" alt="Message me on LinkedIn"></a>&nbsp;
<a href="mailto:a.nunez.valenzia@gmail.com"><img src="assets/btn-email.svg" height="40" alt="Email me"></a>

## Selected work

<a href="https://github.com/Arielnv77/claim-triage-agent"><picture><source media="(max-width: 640px)" srcset="assets/claim-triage-agent-mobile.svg"><img src="assets/claim-triage-agent.svg" width="100%" alt="Claim Triage Agent: a reason, act, observe loop calls three tools, then a safety review runs before the report."></picture></a>

**The problem:** an insurance adjuster has to read a description, photos and a PDF, compare the claim with past cases and check the policy before deciding what to do next.

**The solution:** an agent gathers that evidence and drafts the report. The adjuster decides, and can read every step the agent took.

[See the code](https://github.com/Arielnv77/claim-triage-agent) &nbsp; `FastAPI` `Qdrant` `fastembed` `Docker Compose`

### How it's designed

<picture><source media="(max-width: 640px)" srcset="assets/architecture-mobile.svg"><img src="assets/architecture.svg" width="100%" alt="A claim passes intake checks, the agent and a safety review before it becomes a report. The agent calls past claims, a repair cost table and a policy coverage table."></picture>

- **Repair costs are looked up in a table, not written by the model.** A made-up figure in a claim is worse than no figure. The price: the table needs upkeep, and the model still judges type and severity.
- **Checks run before the agent.** A claim with personal data or off-topic content stops before the agent spends anything on it. The price: the rules are conservative, so unusual formats can slip through.
- **A report that fails its safety review is rewritten once, then blocked.** An unchecked report should never reach the adjuster. The price: some valid claims end up handled by hand.

**To take it to real volume** I would move reports from memory to a database, run triage in a queue instead of inside the request, and add authentication.

<br>

<a href="https://github.com/Arielnv77/clinical-risk-engine"><picture><source media="(max-width: 640px)" srcset="assets/clinical-risk-engine-mobile.svg"><img src="assets/clinical-risk-engine.svg" width="100%" alt="Clinical Risk Engine: each factor pushes the risk score until it crosses the 0.4 threshold and is flagged for a clinician."></picture></a>

**The problem:** at discharge, a clinician has to judge from dozens of variables who is likely to be back within 30 days.

**The solution:** a risk score with the factors behind it, built on data from 69,990 diabetic patients. It is a demonstration, not a tool for real clinical use.

**The key decision:** missing a high-risk patient costs more than a false alarm, so the threshold favours recall. It catches 85% of readmissions at 11% precision (AUC 0.68).

[See the code](https://github.com/Arielnv77/clinical-risk-engine) &nbsp; `XGBoost` `SHAP` `FastAPI` `Streamlit` `Docker` `GitHub Actions`

<br>

<a href="https://github.com/Arielnv77/ai-revenue-copilot"><picture><source media="(max-width: 640px)" srcset="assets/revenueos-mobile.svg"><img src="assets/revenueos.svg" width="100%" alt="RevenueOS: a sales history continues into a forecast with a widening uncertainty range."></picture></a>

**The problem:** a small business has its sales in a spreadsheet and nobody to analyse them.

**The solution:** upload the file and get a forecast, customer segments, a PDF report and answers to questions in plain language.

**The key decision:** an LLM turns each question into Pandas code, so that code is checked before it runs and imports are blocked.

[See the code](https://github.com/Arielnv77/ai-revenue-copilot) &nbsp; `Prophet` `scikit-learn` `FastAPI` `Streamlit` `Docker`

## Platform work

These were team projects at university. This is the part I did in each:

- **Real-time streaming:** I built three Flink jobs on Kafka that processed 45,767 events, with a different time window for each business question. Suspicious orders raise an alert in about a minute.
- **Monitoring under load:** I built and instrumented the service, then ran the load tests: 100,040 requests with no monitoring data lost. The bottleneck turned out to be payment timeouts, not the monitoring.
- **Server configuration:** I automated it with Ansible in 17 tasks. Running it a second time changes nothing, which is the point.
- **Microservices design:** I reviewed a seven-service Kubernetes architecture and resolved three design conflicts before delivery.

## What I work with

<picture><source media="(max-width: 640px)" srcset="assets/stack-mobile.svg"><img src="assets/stack.svg" width="100%" alt="Agents: tool calling, RAG, Qdrant, guardrails, evals. Models: XGBoost, scikit-learn, SHAP, Prophet, PyTorch. Services: Python, FastAPI, Streamlit, Docker, CI/CD. Data: SQL, BigQuery, Supabase, MongoDB, n8n. Platform: Kafka, Flink, Ansible, Prometheus, Grafana."></picture>

<details>
<summary><b>More projects</b></summary>
<br>

| Project | What it does |
| --- | --- |
| [Fraud detection](https://github.com/Arielnv77/fraud-detection-model) | The modeling part of a team project: XGBoost on imbalanced data, a tuned decision threshold and SHAP explanations |
| [Business metrics monitoring](https://github.com/Arielnv77/business-metrics-monitoring-n8n) | An n8n workflow that receives metrics by webhook and records only the ones that need action |
| [Lung X-ray pipeline](https://github.com/Arielnv77/lung-xray-pipeline) | Enhances and segments chest X-rays with classical computer vision in OpenCV |
| [Image captioning](https://github.com/Arielnv77/image-captioning-attention) | A ResNet encoder and attention decoder in PyTorch, with an analysis of why it fails |
| [Heart disease classifier](https://github.com/Arielnv77/heart-disease-classification-project) | A clinical classifier with a FastAPI endpoint and a Streamlit dashboard |
| [Car matcher](https://github.com/Arielnv77/car-matcher-mongodb) | A MongoDB vehicle database built for complex filtering |

</details>
