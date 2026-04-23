import json
from datetime import date, datetime

import streamlit as st


st.set_page_config(page_title="Product Development Tracker", page_icon="💄", layout="wide")


STAGES = ["Formulation", "Packaging", "Design", "Suppliers", "Deadline"]
STATUS_OPTIONS = ["Not started", "In progress", "Completed", "Blocked"]


def default_projects():
    return [
        {
            "name": "Lip Oil Black Seed",
            "category": "Makeup",
            "supplier": "Maison Example",
            "deadline": str(date.today()),
            "notes": "Priority project for next launch.",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "stages": {
                "Formulation": "In progress",
                "Packaging": "Not started",
                "Design": "Not started",
                "Suppliers": "In progress",
                "Deadline": "In progress",
            },
        }
    ]


def initialize_state():
    if "projects" not in st.session_state:
        st.session_state.projects = default_projects()


def progress_percent(project):
    completed = sum(1 for status in project["stages"].values() if status == "Completed")
    return int((completed / len(STAGES)) * 100)


def project_status_badge(status):
    if status == "Completed":
        return "✅"
    if status == "In progress":
        return "🟡"
    if status == "Blocked":
        return "⛔"
    return "⚪"


def export_projects():
    return json.dumps(st.session_state.projects, indent=2, ensure_ascii=False)


def import_projects(uploaded_file):
    try:
        content = json.load(uploaded_file)
        if isinstance(content, list):
            st.session_state.projects = content
            st.success("Projects imported successfully.")
        else:
            st.error("Invalid file format. Please upload a JSON list.")
    except Exception as exc:
        st.error(f"Import failed: {exc}")


initialize_state()

st.title("💄 Product Development Tracker")
st.write(
    "Track your cosmetics product development projects step by step: "
    "formulation, packaging, design, suppliers, and deadlines."
)

with st.sidebar:
    st.header("Add a new project")

    with st.form("new_project_form", clear_on_submit=True):
        name = st.text_input("Project name")
        category = st.text_input("Category", placeholder="e.g. Skincare, Makeup, Fragrance")
        supplier = st.text_input("Main supplier")
        deadline = st.date_input("Deadline", value=date.today())
        notes = st.text_area("Notes", placeholder="Key information, risks, or next steps")
        submitted = st.form_submit_button("Create project")

        if submitted:
            if not name.strip():
                st.error("Project name is required.")
            else:
                new_project = {
                    "name": name.strip(),
                    "category": category.strip(),
                    "supplier": supplier.strip(),
                    "deadline": str(deadline),
                    "notes": notes.strip(),
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "stages": {stage: "Not started" for stage in STAGES},
                }
                st.session_state.projects.append(new_project)
                st.success(f'Project "{name}" created.')

    st.divider()
    st.subheader("Data")
    st.download_button(
        label="Download data as JSON",
        data=export_projects(),
        file_name="product_projects.json",
        mime="application/json",
    )

    uploaded_file = st.file_uploader("Import JSON data", type=["json"])
    if uploaded_file is not None:
        import_projects(uploaded_file)

    if st.button("Reset demo data"):
        st.session_state.projects = default_projects()
        st.success("Demo data restored.")

st.subheader("Overview")

if not st.session_state.projects:
    st.info("No projects yet. Add your first project from the sidebar.")
else:
    total_projects = len(st.session_state.projects)
    completed_projects = sum(1 for p in st.session_state.projects if progress_percent(p) == 100)
    in_progress_projects = sum(1 for p in st.session_state.projects if 0 < progress_percent(p) < 100)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total projects", total_projects)
    col2.metric("Projects in progress", in_progress_projects)
    col3.metric("Completed projects", completed_projects)

    st.divider()
    st.subheader("Project list")

    for index, project in enumerate(st.session_state.projects):
        progress = progress_percent(project)
        title = f"{project['name']} — {progress}% complete"
        with st.expander(title, expanded=False):
            top_col1, top_col2, top_col3 = st.columns(3)
            top_col1.write(f"**Category:** {project['category'] or '-'}")
            top_col2.write(f"**Supplier:** {project['supplier'] or '-'}")
            top_col3.write(f"**Deadline:** {project['deadline']}")

            st.write(f"**Created at:** {project['created_at']}")
            st.write(f"**Notes:** {project['notes'] or '-'}")
            st.progress(progress / 100)

            st.markdown("### Update project stages")
            stage_cols = st.columns(len(STAGES))
            updated_stages = {}

            for i, stage in enumerate(STAGES):
                current_value = project["stages"].get(stage, "Not started")
                updated_stages[stage] = stage_cols[i].selectbox(
                    stage,
                    STATUS_OPTIONS,
                    index=STATUS_OPTIONS.index(current_value) if current_value in STATUS_OPTIONS else 0,
                    key=f"{stage}_{index}",
                )

            action_col1, action_col2 = st.columns(2)

            if action_col1.button("Save updates", key=f"save_{index}"):
                st.session_state.projects[index]["stages"] = updated_stages
                st.success(f'Project "{project["name"]}" updated.')

            if action_col2.button("Delete project", key=f"delete_{index}"):
                st.session_state.projects.pop(index)
                st.warning(f'Project "{project["name"]}" deleted.')
                st.rerun()

            st.markdown("### Stage summary")
            for stage in STAGES:
                status = st.session_state.projects[index]["stages"].get(stage, "Not started")
                st.write(f"{project_status_badge(status)} **{stage}:** {status}")

st.divider()
st.caption(
    "Simple Streamlit app with minimal dependencies: ideal for a beginner project and easy deployment."
)
