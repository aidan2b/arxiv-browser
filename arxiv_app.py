"""ArXiv Paper Browser — Streamlit UI for fetching recent papers by category."""

import re

import arxiv
import requests
import streamlit as st
from bs4 import BeautifulSoup

TAXONOMY_URL = "https://arxiv.org/category_taxonomy"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) arxiv-browser/1.0"}


@st.cache_data(ttl=86400, show_spinner="Loading arXiv category taxonomy...")
def get_categories():
    resp = requests.get(TAXONOMY_URL, timeout=30, headers=HEADERS)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    categories = []
    for div in soup.find_all("div", class_="columns divided"):
        h4 = div.find("h4")
        if not h4:
            continue
        code = h4.contents[0].strip() if h4.contents else ""
        span = h4.find("span")
        name = span.text.strip("()") if span else ""
        if code:
            categories.append({"Code": code, "Name": name})
    return categories


@st.cache_data(ttl=3600, show_spinner="Fetching papers from arXiv API...")
def fetch_papers(category_code: str, max_results: int):
    search = arxiv.Search(
        query=f"cat:{category_code}",
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate,
    )
    papers = []
    for r in arxiv.Client().results(search):
        papers.append(
            {
                "title": r.title,
                "authors": [str(a) for a in r.authors],
                "categories": r.categories,
                "summary": r.summary,
                "abs_url": r.entry_id,  # https://arxiv.org/abs/...
                "pdf_url": r.pdf_url,  # http://arxiv.org/pdf/...vN.pdf
            }
        )
    return papers


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_pdf_bytes(url: str) -> bytes:
    resp = requests.get(url, timeout=60, headers=HEADERS)
    resp.raise_for_status()
    return resp.content


def safe_filename(title: str) -> str:
    return re.sub(r"[^\w \-().]", "_", title)[:120].strip() + ".pdf"


st.title("ArXiv Paper Browser")

categories = get_categories()
category = st.selectbox(
    "Select a category:",
    options=categories,
    format_func=lambda x: f"{x['Code']} ({x['Name']})",
)
max_results = st.slider("Max papers", 1, 100, 20)

if st.button("Fetch Papers"):
    st.session_state["papers"] = fetch_papers(category["Code"], max_results)
    st.session_state["papers_label"] = (
        f"{category['Name']} ({category['Code']})"
    )
    # Drop stale PDF bytes from a previous fetch
    for k in [k for k in st.session_state if k.startswith("pdf_")]:
        del st.session_state[k]

papers = st.session_state.get("papers")
if papers:
    st.write(
        f"Showing {len(papers)} papers from **{st.session_state['papers_label']}**, "
        "newest first."
    )

    for i, p in enumerate(papers):
        with st.container(border=True):
            st.markdown(f"#### [{p['title']}]({p['abs_url']})")
            st.write(f"**Authors:** {', '.join(p['authors'])}")
            st.write(f"**Categories:** {', '.join(p['categories'])}")
            with st.expander("Read summary"):
                st.write(p["summary"])

            # Lazy PDF download: fetch bytes only when asked for, so a page
            # render never pulls N PDFs into memory.
            if st.button("Get PDF", key=f"get_{i}"):
                try:
                    st.session_state[f"pdf_{i}"] = fetch_pdf_bytes(p["pdf_url"])
                except requests.RequestException as e:
                    st.error(f"PDF download failed: {e}")
            if f"pdf_{i}" in st.session_state:
                st.download_button(
                    "Save PDF",
                    st.session_state[f"pdf_{i}"],
                    file_name=safe_filename(p["title"]),
                    key=f"save_{i}",
                )