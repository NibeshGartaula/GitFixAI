import re
import requests
import streamlit as st

st.set_page_config(page_title="GitHub Issue Solver")

# Prevent crash when .streamlit/secrets.toml is missing
try:
    OPEN_ROUTER_API_KEY = st.secrets.get("OPENROUTER_API_KEY", "")
except Exception:
    OPEN_ROUTER_API_KEY = ""

MODEL = "openrouter/free"

if "issues" not in st.session_state:
    st.session_state.issues = []
if "selected_index" not in st.session_state:
    st.session_state.selected_index = 0


def parse_github_url(url):
    match = re.search(r"github\.com/([^/\s]+)/([^/\s#?]+)", url.strip())
    if not match:
        return None, None
    owner, repo = match.groups()
    # Strip trailing .git so GitHub API resolves the repository cleanly
    repo = re.sub(r"\.git$", "", repo)
    return owner, repo


def fetch_issues(owner, repo):
    url = f"https://api.github.com/repos/{owner}/{repo}/issues"
    try:
        response = requests.get(
            url,
            params={"state": "open", "per_page": 20},
            headers={"Accept": "application/vnd.github+json"},
            timeout=10,
        )
    except requests.RequestException as exc:
        st.error(f"Network error while fetching issues: {exc}")
        return []

    if response.status_code != 200:
        try:
            message = response.json().get("message", response.text)
        except ValueError:
            message = response.text
        st.error(f"GitHub Error ({response.status_code}): {message}")
        return []

    try:
        data = response.json()
    except ValueError:
        st.error("Invalid JSON response received from GitHub.")
        return []

    return [issue for issue in data if "pull_request" not in issue]


def solve_issue(title, body):
    if not OPEN_ROUTER_API_KEY:
        return "Error: OPENROUTER_API_KEY is missing. Please add it to .streamlit/secrets.toml."

    prompt = f"""
You are an experienced open-source contributor.

Issue Title:
{title}

Issue Description:
{body or "(No description provided)"}

Provide:
1. Root Cause
2. Fix Plan
3. Files Likely To Edit
4. Example Code Hint
5. Testing Steps
"""
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPEN_ROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=30,
        )
    except requests.RequestException as exc:
        return f"Network error while contacting OpenRouter: {exc}"

    if response.status_code != 200:
        try:
            err = response.json().get("error", {})
            msg = err.get("message", response.text)
        except ValueError:
            msg = response.text
        return f"Error {response.status_code}: {msg}"

    try:
        return response.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError):
        return "Error: Unexpected response format received from OpenRouter."


st.title("GitHub Issue Solver")
st.write("Fetch GitHub issues and generate AI-powered fix suggestions.")

repo_url = st.text_input(
    "GitHub Repository URL", placeholder="https://github.com/owner/repo"
)

if st.button("Fetch Issues"):
    owner, repo = parse_github_url(repo_url)
    if not owner or not repo:
        st.error("Enter a valid GitHub repository URL")
        st.stop()

    with st.spinner("Fetching issues..."):
        st.session_state.issues = fetch_issues(owner, repo)
        st.session_state.selected_index = 0

if st.session_state.issues:
    selected_issue = st.selectbox(
        "Choose an Issue",
        st.session_state.issues,
        index=st.session_state.selected_index,
        format_func=lambda x: f"#{x['number']} - {x['title']}",
    )

    with st.expander("Issue Details"):
        st.markdown(selected_issue.get("body") or "_No description provided._")

    if st.button("Generate Solution"):
        with st.spinner("Analyzing issue..."):
            solution = solve_issue(
                selected_issue["title"], selected_issue.get("body", "")
            )

        st.subheader("AI Solution")
        st.markdown(solution)

        st.download_button(
            "Download Solution",
            data=solution,
            file_name=f"issue_{selected_issue['number']}_solution.txt",
            mime="text/plain",
        )
