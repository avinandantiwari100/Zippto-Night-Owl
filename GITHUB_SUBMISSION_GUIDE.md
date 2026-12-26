# GitHub + Live Dashboard Submission Guide (Windows)

## A. Put the project on your computer
1. Download `Zippto-Night-Owl-Project.zip` from ChatGPT.
2. Extract it. Keep the folder name `Zippto-Night-Owl`.
3. Open VS Code → File → Open Folder → select `Zippto-Night-Owl`.

## B. Run the project locally
Open Terminal in VS Code and run these commands one by one:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/run_analysis.py
python src/bonus_analysis.py
streamlit run dashboard/app.py
```

If PowerShell blocks activation, use:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

The dashboard should open in your browser at the local address shown by Streamlit (usually `http://localhost:8501`).

## C. Create the GitHub repository
1. Sign in to GitHub.
2. Click **New repository**.
3. Repository name: `Zippto-Night-Owl`.
4. Choose **Public** if the competition requires evaluator access and the dataset terms permit public sharing.
5. Do not initialize another README, `.gitignore` or license; this folder already contains project files.
6. Create the repository and copy its HTTPS URL.

## D. Push the folder from VS Code
Open the VS Code terminal at the project root. Replace the URL below with your own repository URL:

```bash
git init
git add .
git status
git commit -m "Build Zippto Night Owl data analysis"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/Zippto-Night-Owl.git
git push -u origin main
```

If Git asks for identity, set it once:
```bash
git config --global user.name "Your GitHub Name"
git config --global user.email "your-github-email@example.com"
```

Do not share your password or personal access token in ChatGPT. Complete any GitHub sign-in prompt locally.

## E. Deploy the interactive dashboard (recommended)
1. Open Streamlit Community Cloud: https://share.streamlit.io/
2. Sign in using GitHub.
3. Choose **Create app**.
4. Select your `Zippto-Night-Owl` repository and `main` branch.
5. Main file path: `dashboard/app.py`.
6. Deploy. Streamlit installs packages from the root `requirements.txt`.
7. Open the app URL and test city, hour-band, week and experiment-group filters plus the order drill-down.

## F. What to submit
- **GitHub repository URL:** `https://github.com/YOUR-USERNAME/Zippto-Night-Owl`
- **Live dashboard URL:** the URL Streamlit gives you (if the form accepts an additional link).
- Check the repository is public or that the evaluator has access.
- Do not submit until `reports/answer_table.csv`, `reports/data_quality_report.md`, `reports/experiment_readout.md`, `reports/cfo_memo.md` and the dashboard are present.

## G. Final checks
- Open the GitHub README and confirm the project description is visible.
- Open the answer table and confirm all 12 questions have an answer and calculation/query.
- Open the dashboard URL in an incognito/private browser window.
- Confirm no local-only paths, credentials or API keys are committed.
