GitHub Issue Solver

​Paste a public GitHub repo link, pick an open issue, and get a fix plan from an AI model through OpenRouter.

​It skips pull requests so you only see actual issues. For each one you select, it breaks the answer into five parts: root cause, fix plan, files likely to edit, an example code hint, and testing steps. You can also download the output as a .txt file.

​What changed
​Fixed URL parsing so trailing slashes, .git links, and extra query strings don't break the lookup.
​Added safe handling for missing .streamlit/secrets.toml files, network timeouts, API errors, and bad JSON responses. The app still loads if your API key isn't set yet.
​
Tech stack
​Python, Streamlit, Requests, GitHub REST API, and OpenRouter Chat Completions API.
​
 ``` 
 Project structure 
 ``` 
 ```
GitHub-Issue-Solver/
├── .streamlit/
│   └── secrets.toml      # Your local API key (keep this out of Git)
├── app.py                # Main Streamlit app
└── README.md             # Project guide
```
How to run it

1. Clone the repo and go into the folder:
git clone https://github.com/<your-username>/GitHub-Issue-Solver.git
cd GitHub-Issue-Solver

2. Create and Activate a Virtual environment:
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

3. Install the packages:
pip install streamlit requests

4. Add your OpenRouter key in
.streamlit/secrets.toml:
 OPENROUTER_API_KEY = "your_openrouter_api_key_here"

5. Start the app:
streamlit run app.py

How to use it
Open the app, paste a public GitHub repo URL like [https://github.com/owner/repo](https://github.com/owner/repo), and click Fetch Issues. It pulls up to 20 open issues. Pick one from the dropdown, expand Issue Details if you want to read the full description, then click Generate Solution. Hit Download Solution to save it as a .txt file.

License
This repository does not include a license file yet. Until one is added, the code is under the default "all rights reserved" terms.
