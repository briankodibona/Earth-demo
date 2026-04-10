import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
from datetime import datetime, date
from urllib.parse import quote_plus

# ----------------------------
# Page + Theme
# ----------------------------
st.set_page_config(
    page_title="Brian Kodibona | Research Portfolio",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------
# Small utilities
# ----------------------------
def clamp_df(df: pd.DataFrame, limit: int = 5000) -> pd.DataFrame:
    return df.head(limit) if len(df) > limit else df

def safe_contains(row: pd.Series, query: str) -> bool:
    q = str(query).lower().strip()
    if not q:
        return True
    return q in " ".join(map(str, row.values)).lower()

def metric_delta(current: float, previous: float) -> str:
    if previous == 0:
        return "—"
    diff = ((current - previous) / abs(previous)) * 100
    return f"{diff:+.1f}%"

def md_badge(text: str) -> str:
    return f"<span class='tag'>{text}</span>"

# ----------------------------
# Global CSS
# ----------------------------
st.markdown(
    """
<style>
:root{
  --bg:#0b1220;
  --card:#0f1a2d;
  --card2:#0c1526;
  --text:#e7eefc;
  --muted:#a9b7d0;
  --accent:#7aa2ff;
  --accent2:#66e3c4;
  --warn:#ffcc66;
  --danger:#ff6b6b;
  --border:rgba(255,255,255,.08);
  --shadow: 0 10px 30px rgba(0,0,0,.35);
  --radius:18px;
}

section.main > div { padding-top: 1rem; }

.block-container{
  max-width: 1200px;
}

.big-title{
  font-size: 2.2rem;
  font-weight: 800;
  letter-spacing: .2px;
  margin-bottom: .25rem;
}

.subtitle{
  color: var(--muted);
  font-size: 1.03rem;
  margin-top: 0;
}

.hero{
  background: linear-gradient(135deg, rgba(122,162,255,.18), rgba(102,227,196,.12));
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px 22px;
  box-shadow: var(--shadow);
}

.card{
  background: rgba(15, 26, 45, .7);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 16px 10px 16px;
  box-shadow: var(--shadow);
}

.card h3{
  margin-top: 0;
}

.kpi{
  background: rgba(12, 21, 38, .6);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 12px 14px;
}

.kpi .label{
  color: var(--muted);
  font-size: .86rem;
}

.kpi .value{
  font-size: 1.5rem;
  font-weight: 800;
  margin-top: 2px;
}

.kpi .delta{
  color: var(--accent2);
  font-size: .9rem;
  margin-top: 3px;
}

.tag{
  display:inline-block;
  padding: .22rem .55rem;
  border: 1px solid var(--border);
  border-radius: 999px;
  background: rgba(122,162,255,.08);
  color: var(--text);
  font-size: .82rem;
  margin-right: .35rem;
  margin-bottom: .35rem;
}

.small-muted{
  color: var(--muted);
  font-size: .92rem;
}

hr{
  border: none;
  height: 1px;
  background: var(--border);
  margin: 16px 0;
}

a { text-decoration: none; }
</style>
""",
    unsafe_allow_html=True,
)

# ----------------------------
# Sidebar
# ----------------------------
st.sidebar.markdown("## 🧭 Navigation")
menu = st.sidebar.radio(
    "Go to:",
    ["Profile", "Publications", "STEM Explorer", "Projects", "Contact"],
    index=0,
)

st.sidebar.markdown("---")
st.sidebar.markdown("## ⚙️ Personalize")
accent_mode = st.sidebar.selectbox("Theme feel", ["Calm", "Vibrant", "Minimal"], index=0)
compact_tables = st.sidebar.toggle("Compact tables", value=False)
show_debug = st.sidebar.toggle("Show debug info", value=False)

# Dynamic accent tweaks
if accent_mode == "Vibrant":
    st.markdown(
        """
<style>
.hero{ background: linear-gradient(135deg, rgba(255,204,102,.18), rgba(122,162,255,.18)); }
.tag{ background: rgba(102,227,196,.12); }
</style>
""",
        unsafe_allow_html=True,
    )
elif accent_mode == "Minimal":
    st.markdown(
        """
<style>
.hero{ background: rgba(15, 26, 45, .5); }
.tag{ background: rgba(255,255,255,.04); }
</style>
""",
        unsafe_allow_html=True,
    )

# ----------------------------
# Default data (with a little more realism)
# ----------------------------
@st.cache_data(show_spinner=False)
def load_demo_data():
    physics = pd.DataFrame(
        {
            "Experiment": ["Alpha Decay", "Beta Decay", "Gamma Ray Analysis", "Quark Study", "Higgs Boson"],
            "Energy (MeV)": [4.2, 1.5, 2.9, 3.4, 7.1],
            "Date": pd.date_range(start="2024-01-01", periods=5, freq="30D"),
            "Outcome": ["Stable", "Stable", "Review", "Promising", "Breakthrough"],
        }
    )

    astronomy = pd.DataFrame(
        {
            "Celestial Object": ["Mars", "Venus", "Jupiter", "Saturn", "Moon"],
            "Brightness (Magnitude)": [-2.0, -4.6, -1.8, 0.2, -12.7],
            "Observation Date": pd.date_range(start="2024-01-10", periods=5, freq="20D"),
            "Telescope": ["Reflector", "Refractor", "Reflector", "Radio", "Optical"],
        }
    )

    weather = pd.DataFrame(
        {
            "City": ["Cape Town", "London", "New York", "Tokyo", "Sydney"],
            "Temperature (°C)": [25, 10, -3, 15, 30],
            "Humidity (%)": [65, 70, 55, 80, 50],
            "Recorded Date": pd.date_range(start="2024-01-05", periods=5, freq="14D"),
            "Condition": ["Sunny", "Cloudy", "Snow", "Rain", "Sunny"],
        }
    )

    # Projects you can evolve over time
    projects = pd.DataFrame(
        {
            "Project": [
                "Proof Assistant Playground",
                "STEM Data Dashboard",
                "ML Notes & Experiments",
                "Optimization Toolkit",
            ],
            "Category": ["Math/Logic", "Data Apps", "Machine Learning", "Math/CS"],
            "Status": ["Active", "Active", "Exploring", "Planned"],
            "Highlights": [
                "Lean-style formal reasoning experiments and notes.",
                "Streamlit dashboards for exploration & storytelling.",
                "Training small models; tracking metrics; clean notebooks.",
                "Gradient methods, constraints, visual intuition tools.",
            ],
            "Year": [2026, 2026, 2025, 2026],
        }
    )

    return physics, astronomy, weather, projects


physics_data, astronomy_data, weather_data, projects_data = load_demo_data()

# ----------------------------
# Header / Hero (shown on every page)
# ----------------------------
name = "Brian Matau Kodibona"
field = "Mathematics and Computer Science"
institution = "University of South Africa (UNISA)"

colA, colB = st.columns([2.3, 1], vertical_alignment="center")
with colA:
    st.markdown(
        f"""
<div class="hero">
  <div class="big-title">{name}</div>
  <p class="subtitle">
    {field} • {institution} <br/>
    <span class="small-muted">Portfolio & Research Lab Notebook (Streamlit)</span>
  </p>
  <div>
    {md_badge("AI / ML")}
    {md_badge("Data Science")}
    {md_badge("Optimization")}
    {md_badge("Formal Methods")}
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
with colB:
    today = date.today()
    st.markdown(
        f"""
<div class="card">
  <h3 style="margin:0;">📅 Today</h3>
  <p class="small-muted" style="margin:.35rem 0 0 0;">{today.strftime("%A, %d %B %Y")}</p>
  <hr/>
  <p class="small-muted" style="margin:.35rem 0 0 0;">
    Tip: Keep this app updated as your living portfolio.
  </p>
</div>
""",
        unsafe_allow_html=True,
    )

st.write("")

# ----------------------------
# PROFILE
# ----------------------------
if menu == "Profile":
    left, right = st.columns([1.25, 1], vertical_alignment="top")

    with left:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("👤 About")
        st.write(
            """
I work at the intersection of **mathematics and computer science**, building practical tools,
experiments, and dashboards that make complex ideas easier to explore.

This page is designed as a **living portfolio**: add new projects, upload your publications,
and use the STEM explorer to showcase interactive data work.
"""
        )
        st.markdown("**Current focus areas:**", unsafe_allow_html=True)
        st.markdown(
            f"""
{md_badge("Machine Learning")}
{md_badge("Data Visualization")}
{md_badge("Mathematical Modeling")}
{md_badge("Algorithms")}
{md_badge("Research Writing")}
""",
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.write("")
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("🧠 Skills Snapshot (interactive)")
        skill_map = {
            "Python": 80,
            "Data Analysis": 75,
            "ML Foundations": 70,
            "Mathematics": 85,
            "Streamlit": 78,
            "Writing & Communication": 72,
        }
        chosen = st.multiselect("Choose skills to display", list(skill_map.keys()), default=list(skill_map.keys()))
        skills_df = pd.DataFrame(
            {"Skill": chosen, "Proficiency": [skill_map[s] for s in chosen]}
        ).sort_values("Proficiency", ascending=False)

        chart = (
            alt.Chart(skills_df)
            .mark_bar()
            .encode(
                x=alt.X("Proficiency:Q", scale=alt.Scale(domain=[0, 100])),
                y=alt.Y("Skill:N", sort="-x"),
                tooltip=["Skill", "Proficiency"],
            )
            .properties(height=240)
        )
        st.altair_chart(chart, use_container_width=True)

        st.caption("Adjust the list to match your real skill set over time.")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("🖼️ Research Theme")
        st.image(
            "https://online.aber.ac.uk/media/mageplaza/blog/post/r/o/robot-working-with-ai.jpg",
            caption="AI and Machine Learning — building models, tools, and explanations.",
            use_container_width=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.write("")
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("📌 Quick KPIs (auto-updating)")
        # Use built-in demo data to create "portfolio metrics"
        total_experiments = len(physics_data)
        total_observations = len(astronomy_data)
        total_cities = weather_data["City"].nunique()

        # Fake previous period to show deltas dynamically
        prev_experiments = max(1, total_experiments - 1)
        prev_observations = max(1, total_observations - 2)
        prev_cities = max(1, total_cities - 1)

        k1, k2, k3 = st.columns(3)
        with k1:
            st.markdown(
                f"""
<div class="kpi">
  <div class="label">Experiments Logged</div>
  <div class="value">{total_experiments}</div>
  <div class="delta">{metric_delta(total_experiments, prev_experiments)}</div>
</div>
""",
                unsafe_allow_html=True,
            )
        with k2:
            st.markdown(
                f"""
<div class="kpi">
  <div class="label">Observations Logged</div>
  <div class="value">{total_observations}</div>
  <div class="delta">{metric_delta(total_observations, prev_observations)}</div>
</div>
""",
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                f"""
<div class="kpi">
  <div class="label">Cities Tracked</div>
  <div class="value">{total_cities}</div>
  <div class="delta">{metric_delta(total_cities, prev_cities)}</div>
</div>
""",
                unsafe_allow_html=True,
            )

        st.markdown("<hr/>", unsafe_allow_html=True)
        st.markdown("**Mini bio generator (dynamic):**")
        vibe = st.selectbox("Choose tone", ["Academic", "Tech", "Friendly"], index=1)
        focus = st.text_input("Focus keyword", "AI + Mathematics")
        if vibe == "Academic":
            bio = f"I am a student researcher in {field}, exploring {focus} through rigorous modeling, experiments, and clear communication."
        elif vibe == "Tech":
            bio = f"I build practical tools in {focus}, combining math intuition with code to ship dashboards, prototypes, and research notes."
        else:
            bio = f"I'm Brian — I explore {focus} and share what I learn through interactive apps, clean visuals, and simple explanations."
        st.info(bio)
        st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------
# PUBLICATIONS
# ----------------------------
elif menu == "Publications":
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("📚 Publications Manager")
    st.write(
        "Upload a **CSV** of publications (recommended columns: Title, Authors, Venue, Year, Keywords, Link). "
        "You can filter, visualize trends, and export a cleaned subset."
    )
    st.markdown("</div>", unsafe_allow_html=True)
    st.write("")

    c1, c2 = st.columns([1.2, 1], vertical_alignment="top")

    with c1:
        uploaded_file = st.file_uploader("Upload Publications CSV", type="csv")

        # Provide a starter template download
        template = pd.DataFrame(
            {
                "Title": ["Example Paper Title"],
                "Authors": ["B. Kodibona, Coauthor"],
                "Venue": ["Workshop / Journal"],
                "Year": [2026],
                "Keywords": ["AI; Math; Visualization"],
                "Link": ["https://example.com"],
            }
        )
        st.download_button(
            "Download CSV template",
            data=template.to_csv(index=False).encode("utf-8"),
            file_name="publications_template.csv",
            mime="text/csv",
        )

        st.write("")

        if uploaded_file:
            pubs = pd.read_csv(uploaded_file)
        else:
            st.info("No file uploaded yet — showing a small demo dataset.")
            pubs = pd.DataFrame(
                {
                    "Title": [
                        "Interpretable Optimization for Student Projects",
                        "A Streamlit Framework for STEM Exploration",
                        "Notes on Probabilistic Thinking for ML",
                    ],
                    "Authors": [
                        "Brian M. Kodibona",
                        "Brian M. Kodibona",
                        "Brian M. Kodibona",
                    ],
                    "Venue": ["Preprint", "Demo", "Notes"],
                    "Year": [2026, 2026, 2025],
                    "Keywords": ["Optimization; ML", "Streamlit; Data Viz", "Probability; ML"],
                    "Link": ["", "", ""],
                }
            )

        pubs = pubs.copy()

        # Normalize Year
        if "Year" in pubs.columns:
            pubs["Year"] = pd.to_numeric(pubs["Year"], errors="coerce").astype("Int64")

        # Filters
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### 🔎 Filters")

        q = st.text_input("Search (title/authors/venue/keywords)", "")
        years = sorted([int(y) for y in pubs["Year"].dropna().unique()]) if "Year" in pubs.columns else []
        year_sel = st.multiselect("Year", years, default=years)

        venue_sel = []
        if "Venue" in pubs.columns:
            venues = sorted(pubs["Venue"].dropna().unique().tolist())
            venue_sel = st.multiselect("Venue", venues, default=venues)

        # Apply filters
        filtered = pubs.copy()
        if year_sel and "Year" in filtered.columns:
            filtered = filtered[filtered["Year"].isin(year_sel)]
        if venue_sel and "Venue" in filtered.columns:
            filtered = filtered[filtered["Venue"].isin(venue_sel)]
        if q.strip():
            filtered = filtered[filtered.apply(lambda r: safe_contains(r, q), axis=1)]

        st.caption(f"Showing {len(filtered)} of {len(pubs)} records")
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### 📈 Trends")
        if "Year" in pubs.columns and pubs["Year"].notna().any():
            trend = pubs.dropna(subset=["Year"]).groupby("Year").size().reset_index(name="Count")
            chart = (
                alt.Chart(trend)
                .mark_line(point=True)
                .encode(x="Year:O", y="Count:Q", tooltip=["Year", "Count"])
                .properties(height=240)
            )
            st.altair_chart(chart, use_container_width=True)
        else:
            st.warning("No usable 'Year' column found for trends.")
        st.markdown("</div>", unsafe_allow_html=True)

        st.write("")
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### 🧼 Export cleaned subset")
        st.download_button(
            "Download filtered CSV",
            data=filtered.to_csv(index=False).encode("utf-8"),
            file_name="publications_filtered.csv",
            mime="text/csv",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("### 📄 Publication Table")
    if compact_tables:
        st.dataframe(filtered, use_container_width=True, hide_index=True)
    else:
        st.dataframe(filtered, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------
# STEM EXPLORER
# ----------------------------
elif menu == "STEM Explorer":
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🧪 STEM Data Explorer")
    st.write("Explore datasets with filters, charts, and quick insights. Upload your own CSV to replace the demo data.")
    st.markdown("</div>", unsafe_allow_html=True)
    st.write("")

    tab1, tab2, tab3, tab4 = st.tabs(["Physics", "Astronomy", "Weather", "Upload Your Data"])

    with tab1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### ⚛️ Physics Experiments")

        e_min, e_max = float(physics_data["Energy (MeV)"].min()), float(physics_data["Energy (MeV)"].max())
        energy_filter = st.slider("Energy range (MeV)", 0.0, max(10.0, e_max), (0.0, float(max(10.0, e_max))))
        outcome_sel = st.multiselect("Outcome", sorted(physics_data["Outcome"].unique()), default=sorted(physics_data["Outcome"].unique()))

        pf = physics_data[
            physics_data["Energy (MeV)"].between(energy_filter[0], energy_filter[1])
            & physics_data["Outcome"].isin(outcome_sel)
        ].copy()

        st.caption(f"{len(pf)} of {len(physics_data)} experiments shown")
        st.dataframe(pf, use_container_width=True, hide_index=compact_tables)

        # Chart
        if not pf.empty:
            c = (
                alt.Chart(pf)
                .mark_circle(size=120)
                .encode(
                    x=alt.X("Date:T"),
                    y=alt.Y("Energy (MeV):Q"),
                    tooltip=["Experiment", "Energy (MeV)", "Date", "Outcome"],
                )
                .properties(height=260)
            )
            st.altair_chart(c, use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

    with tab2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### 🔭 Astronomy Observations")

        bmin, bmax = float(astronomy_data["Brightness (Magnitude)"].min()), float(astronomy_data["Brightness (Magnitude)"].max())
        brightness_filter = st.slider(
            "Brightness range (Magnitude)",
            min(-20.0, bmin),
            max(10.0, bmax),
            (min(-20.0, bmin), max(10.0, bmax)),
        )
        telescope_sel = st.multiselect("Telescope", sorted(astronomy_data["Telescope"].unique()), default=sorted(astronomy_data["Telescope"].unique()))

        af = astronomy_data[
            astronomy_data["Brightness (Magnitude)"].between(brightness_filter[0], brightness_filter[1])
            & astronomy_data["Telescope"].isin(telescope_sel)
        ].copy()

        st.caption(f"{len(af)} of {len(astronomy_data)} observations shown")
        st.dataframe(af, use_container_width=True, hide_index=compact_tables)

        if not af.empty:
            c = (
                alt.Chart(af)
                .mark_bar()
                .encode(
                    x=alt.X("Celestial Object:N", sort="-y"),
                    y=alt.Y("Brightness (Magnitude):Q"),
                    tooltip=["Celestial Object", "Brightness (Magnitude)", "Observation Date", "Telescope"],
                )
                .properties(height=260)
            )
            st.altair_chart(c, use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

    with tab3:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### 🌦️ Weather Data")

        temp_filter = st.slider("Temperature (°C)", -20.0, 50.0, (-10.0, 40.0))
        humidity_filter = st.slider("Humidity (%)", 0, 100, (0, 100))
        condition_sel = st.multiselect("Condition", sorted(weather_data["Condition"].unique()), default=sorted(weather_data["Condition"].unique()))

        wf = weather_data[
            weather_data["Temperature (°C)"].between(temp_filter[0], temp_filter[1])
            & weather_data["Humidity (%)"].between(humidity_filter[0], humidity_filter[1])
            & weather_data["Condition"].isin(condition_sel)
        ].copy()

        st.caption(f"{len(wf)} of {len(weather_data)} rows shown")
        st.dataframe(wf, use_container_width=True, hide_index=compact_tables)

        if not wf.empty:
            c = (
                alt.Chart(wf)
                .mark_circle(size=160)
                .encode(
                    x="Temperature (°C):Q",
                    y="Humidity (%):Q",
                    tooltip=["City", "Temperature (°C)", "Humidity (%)", "Condition", "Recorded Date"],
                )
                .properties(height=260)
            )
            st.altair_chart(c, use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

    with tab4:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### 📤 Upload your own dataset")
        st.write("Upload a CSV and explore it with automatic profiling and charts.")
        user_csv = st.file_uploader("Upload any CSV", type=["csv"], key="any_csv")
        if user_csv:
            df = pd.read_csv(user_csv)
            df = clamp_df(df, 5000)
            st.success(f"Loaded {len(df)} rows × {len(df.columns)} columns (showing up to 5000 rows).")

            st.dataframe(df, use_container_width=True, hide_index=compact_tables)

            st.markdown("#### Quick Profile")
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Rows", len(df))
            with c2:
                st.metric("Columns", len(df.columns))
            with c3:
                st.metric("Missing cells", int(df.isna().sum().sum()))

            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if len(numeric_cols) >= 2:
                x_col = st.selectbox("X axis", numeric_cols, index=0)
                y_col = st.selectbox("Y axis", numeric_cols, index=1)
                st.altair_chart(
                    alt.Chart(df).mark_circle(size=80).encode(x=f"{x_col}:Q", y=f"{y_col}:Q", tooltip=list(df.columns)).properties(height=320),
                    use_container_width=True,
                )
            elif len(numeric_cols) == 1:
                col = numeric_cols[0]
                st.altair_chart(
                    alt.Chart(df).mark_bar().encode(x=alt.X(f"{col}:Q", bin=True), y="count()").properties(height=320),
                    use_container_width=True,
                )
            else:
                st.info("No numeric columns found for plotting. Try a dataset with numbers.")
        else:
            st.caption("Tip: Try uploading your own dataset from research, class labs, Kaggle, etc.")
        st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------
# PROJECTS (New: portfolio section)
# ----------------------------
elif menu == "Projects":
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🛠️ Projects Showcase")
    st.write("Add projects as you build them. This section is designed for your future portfolio growth.")
    st.markdown("</div>", unsafe_allow_html=True)
    st.write("")

    left, right = st.columns([1.1, 1], vertical_alignment="top")

    with left:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### ✍️ Add a new project (session)")
        with st.form("add_project"):
            p_name = st.text_input("Project name", "")
            p_cat = st.selectbox("Category", sorted(projects_data["Category"].unique().tolist() + ["Other"]))
            p_status = st.selectbox("Status", ["Active", "Exploring", "Planned", "Completed"])
            p_year = st.number_input("Year", min_value=2020, max_value=2100, value=2026, step=1)
            p_high = st.text_area("Highlights", "What does it do? Why does it matter? What did you learn?")
            submitted = st.form_submit_button("Add project")
        st.caption("Projects added here are stored in session state (they reset on refresh unless you persist to a file).")
        st.markdown("</div>", unsafe_allow_html=True)

        if "projects_live" not in st.session_state:
            st.session_state.projects_live = projects_data.copy()

        if submitted and p_name.strip():
            new_row = pd.DataFrame(
                {
                    "Project": [p_name.strip()],
                    "Category": [p_cat],
                    "Status": [p_status],
                    "Highlights": [p_high.strip()],
                    "Year": [int(p_year)],
                }
            )
            st.session_state.projects_live = pd.concat([st.session_state.projects_live, new_row], ignore_index=True)
            st.success("Project added!")

        st.write("")
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### 📦 Export projects")
        st.download_button(
            "Download projects CSV",
            data=st.session_state.projects_live.to_csv(index=False).encode("utf-8"),
            file_name="projects.csv",
            mime="text/csv",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### 🧭 Browse projects")
        dfp = st.session_state.projects_live.copy()
        cat_sel = st.multiselect("Category", sorted(dfp["Category"].unique()), default=sorted(dfp["Category"].unique()))
        status_sel = st.multiselect("Status", sorted(dfp["Status"].unique()), default=sorted(dfp["Status"].unique()))
        year_min, year_max = int(dfp["Year"].min()), int(dfp["Year"].max())
        year_range = st.slider("Year range", min_value=year_min, max_value=year_max, value=(year_min, year_max))

        dfp = dfp[
            dfp["Category"].isin(cat_sel)
            & dfp["Status"].isin(status_sel)
            & dfp["Year"].between(year_range[0], year_range[1])
        ].copy()

        st.dataframe(dfp, use_container_width=True, hide_index=compact_tables)

        # Simple chart: projects per year
        ycount = dfp.groupby("Year").size().reset_index(name="Count")
        if not ycount.empty:
            st.altair_chart(
                alt.Chart(ycount).mark_bar().encode(x="Year:O", y="Count:Q", tooltip=["Year", "Count"]).properties(height=220),
                use_container_width=True,
            )

        st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------
# CONTACT (Upgraded: contact form + shareable links)
# ----------------------------
elif menu == "Contact":
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("📬 Contact")
    st.write("Use the form to generate a clean message you can copy, or open your email client instantly.")
    st.markdown("</div>", unsafe_allow_html=True)
    st.write("")

    email = "kodibonabrian@gmail.com"
    phone = "+27 76 9980 278"

    c1, c2 = st.columns([1.25, 1], vertical_alignment="top")

    with c1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### ✉️ Message builder")
        sender = st.text_input("Your name", "")
        subject = st.text_input("Subject", "Collaboration / Opportunity")
        message = st.text_area("Message", "Hi Brian,\n\nI found your portfolio and would like to connect about...\n")

        final = f"From: {sender or '[Your Name]'}\nSubject: {subject}\n\n{message}"
        st.code(final, language="text")

        mailto = f"mailto:{email}?subject={quote_plus(subject)}&body={quote_plus(message)}"
        st.link_button("Open email client", mailto)

        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("### 📞 Direct")
        st.write(f"**Email:** {email}")
        st.write(f"**Phone:** {phone}")
        st.markdown("<hr/>", unsafe_allow_html=True)

        st.markdown("### 🌐 Add your links")
        github = st.text_input("GitHub (optional)", "")
        linkedin = st.text_input("LinkedIn (optional)", "")
        website = st.text_input("Website (optional)", "")

        if github.strip():
            st.write(f"**GitHub:** {github}")
        if linkedin.strip():
            st.write(f"**LinkedIn:** {linkedin}")
        if website.strip():
            st.write(f"**Website:** {website}")

        st.caption("Tip: Put these in `st.secrets` later if you don’t want them hard-coded.")
        st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------
# Debug
# ----------------------------
if show_debug:
    st.write("### Debug")
    st.write("Menu:", menu)
    st.write("Accent:", accent_mode)
    st.write("Compact tables:", compact_tables)
    st.write("Session projects rows:", len(st.session_state.projects_live) if "projects_live" in st.session_state else "—")
