"""Premium Road Eye Streamlit smart-road platform."""

import sqlite3
import uuid
from io import BytesIO

import streamlit as st
from PIL import Image, UnidentifiedImageError

import ai
import backend


PAGE_NAMES = [
    "Home",
    "Dashboard",
    "Report a Road",
    "AI Analysis",
    "Reports",
    "Map View",
    "About Us",
    "Ask Road Eye",
]

ISSUE_CHART_LABELS = [
    ("Potholes", "pothole"),
    ("Road Cracks", "cracked_surface"),
    ("Uneven Road Surface", "damaged_surface"),
    ("Waterlogging", "standing_water"),
    ("Loose Gravel / Debris", "debris"),
    ("Damaged Road Edges", None),
    ("Good Road", None),
    ("Uncertain / Manual Review", "uncertain"),
]

SEVERITY_CHART_LABELS = [
    ("High", "high"),
    ("Medium", "medium"),
    ("Low", "low"),
    ("Uncertain", "uncertain"),
]


st.set_page_config(
    page_title="ROAD EYE | Smart Road Intelligence",
    page_icon="🛣️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --navy: #07182d;
        --navy-soft: #102b50;
        --blue: #1479ff;
        --cyan: #19d3c5;
        --ink: #10233f;
        --muted: #65758b;
        --surface: #f5f9fd;
        --surface-blue: #edf6ff;
        --border: #dce8f4;
        --shadow: 0 14px 38px rgba(7, 24, 45, 0.08);
        --shadow-hover: 0 20px 48px rgba(7, 24, 45, 0.13);
    }
    html, body, [class*="css"] {
        font-family: Inter, "Segoe UI", sans-serif;
    }
    .stApp {
        background:
            radial-gradient(circle at 92% 6%, rgba(25, 211, 197, 0.10), transparent 22%),
            linear-gradient(135deg, #ffffff 0%, #f5f9fd 55%, #edf6ff 100%);
    }
    .block-container {
        max-width: 1320px;
        padding-top: 1.8rem;
        padding-bottom: 3.2rem;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #07182d 0%, #102b50 100%);
        border-right: 1px solid rgba(25, 211, 197, 0.18);
        box-shadow: 10px 0 30px rgba(7, 24, 45, 0.10);
    }
    [data-testid="stSidebar"] * { color: #ffffff; }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        border-radius: 0.82rem;
        padding: 0.34rem 0.58rem;
        margin-bottom: 0.28rem;
        border: 1px solid transparent;
        transition: background 0.2s ease, transform 0.2s ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(20, 121, 255, 0.24);
        border-color: rgba(25, 211, 197, 0.18);
        transform: translateX(3px);
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(90deg, #1479ff, #19d3c5);
        border-color: rgba(255,255,255,0.22);
        box-shadow: 0 8px 24px rgba(20, 121, 255, 0.28);
    }
    .logo {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.65rem 0.25rem 1.45rem;
        margin-bottom: 1.15rem;
        border-bottom: 1px solid rgba(255,255,255,0.13);
    }
    .logo-mark {
        width: 44px;
        height: 44px;
        display: grid;
        place-items: center;
        border-radius: 14px;
        background: linear-gradient(135deg, #1479ff, #19d3c5);
        box-shadow: 0 10px 28px rgba(25,211,197,0.32);
        font-size: 1.45rem;
    }
    .logo strong {
        display: block;
        font-size: 1.15rem;
        letter-spacing: 0.12em;
    }
    .logo span {
        color: #9bb8d8;
        font-size: 0.71rem;
        letter-spacing: 0.08em;
    }
    .hero {
        position: relative;
        overflow: hidden;
        min-height: 470px;
        padding: 4.2rem 4.2rem 3.2rem;
        border-radius: 1.6rem;
        color: #ffffff;
        background:
            radial-gradient(circle at 82% 18%, rgba(20,121,255,0.52), transparent 30%),
            linear-gradient(115deg, #07182d 0%, #102b50 68%, #0c3a66 100%);
        box-shadow: 0 26px 64px rgba(7,24,45,0.20);
        animation: rise 0.55s ease-out;
    }
    .hero:after {
        content: "";
        position: absolute;
        width: 440px;
        height: 440px;
        right: -160px;
        bottom: -230px;
        border: 2px solid rgba(25,211,197,0.32);
        border-radius: 50%;
    }
    .eyebrow {
        color: #19d3c5;
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.16em;
        text-transform: uppercase;
    }
    .hero h1 {
        max-width: 850px;
        margin: 0.8rem 0 1rem;
        font-size: clamp(2.8rem, 6.2vw, 5.1rem);
        line-height: 1.01;
        letter-spacing: -0.055em;
    }
    .hero-tagline {
        max-width: 760px;
        color: #9deee8;
        font-size: clamp(1.15rem, 2.4vw, 1.55rem);
        font-weight: 750;
        line-height: 1.35;
        text-shadow: 0 2px 18px rgba(25,211,197,0.16);
    }
    .hero p {
        max-width: 670px;
        color: #c7d7e8;
        line-height: 1.68;
        font-size: 1rem;
    }
    .road-visual {
        position: absolute;
        right: 2.5rem;
        bottom: 1.8rem;
        width: 255px;
        opacity: 0.96;
    }
    .hero-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
        margin-top: 1.25rem;
    }
    .hero-pill {
        padding: 0.42rem 0.72rem;
        border: 1px solid rgba(255,255,255,0.16);
        border-radius: 999px;
        color: #d8e7f6;
        background: rgba(255,255,255,0.07);
        backdrop-filter: blur(8px);
        font-size: 0.78rem;
        font-weight: 700;
    }
    .page-title {
        color: var(--ink);
        font-size: 2.25rem;
        font-weight: 820;
        letter-spacing: -0.04em;
        margin: 0.3rem 0 0.2rem;
    }
    .page-caption {
        color: var(--muted);
        margin-bottom: 1.45rem;
        font-size: 0.98rem;
    }
    .premium-card {
        background: rgba(255,255,255,0.94);
        border: 1px solid var(--border);
        border-radius: 1.15rem;
        padding: 1.25rem;
        box-shadow: var(--shadow);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .premium-card:hover {
        transform: translateY(-3px);
        box-shadow: var(--shadow-hover);
    }
    .card-kicker {
        color: var(--muted);
        font-size: 0.73rem;
        font-weight: 800;
        letter-spacing: 0.09em;
        text-transform: uppercase;
    }
    .feature-icon {
        width: 44px;
        height: 44px;
        display: grid;
        place-items: center;
        margin-bottom: 0.7rem;
        border-radius: 0.85rem;
        background: linear-gradient(135deg, #e8f3ff, #d9fbf7);
        color: #1479ff;
        font-size: 1.35rem;
        box-shadow: inset 0 0 0 1px rgba(20,121,255,0.08);
    }
    .status {
        display: inline-block;
        padding: 0.28rem 0.68rem;
        border-radius: 999px;
        font-size: 0.73rem;
        border: 1px solid rgba(7,24,45,0.06);
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.055em;
    }
    .status-pending { color: #805600; background: #fff1c7; }
    .status-resolved { color: #087c6e; background: #cdf8f2; }
    .severity-low { color: #087c6e; background: #cdf8f2; }
    .severity-medium { color: #805600; background: #fff1c7; }
    .severity-high { color: #b42318; background: #fee4e2; }
    .severity-uncertain { color: #52677f; background: #e7eef7; }
    .caution {
        color: #52677f;
        background: #edf6ff;
        border: 1px solid #c8dff5;
        border-radius: 0.85rem;
        padding: 0.9rem 1rem;
    }
    .analysis-shell {
        background: #ffffff;
        border: 1px solid var(--border);
        border-left: 4px solid var(--cyan);
        border-radius: 1.1rem;
        padding: 1.35rem;
        box-shadow: var(--shadow);
    }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid var(--border);
        border-radius: 1.05rem;
        padding: 1rem;
        box-shadow: var(--shadow);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        box-shadow: var(--shadow-hover);
    }
    [data-testid="stFileUploader"] {
        border: 1px dashed #95b8dc;
        border-radius: 1rem;
        background: #f8fbff;
        padding: 1.15rem;
        box-shadow: inset 0 0 0 1px rgba(20,121,255,0.03);
    }
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input,
    [data-testid="stSelectbox"] > div {
        border-radius: 0.72rem;
    }
    [data-testid="stDataFrame"],
    [data-testid="stVegaLiteChart"] {
        border: 1px solid var(--border);
        border-radius: 1.05rem;
        background: #ffffff;
        box-shadow: var(--shadow);
        overflow: hidden;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 1.05rem;
        border-color: var(--border) !important;
        box-shadow: var(--shadow);
    }
    .stButton > button {
        border-radius: 0.72rem;
        font-weight: 760;
        min-height: 2.75rem;
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 26px rgba(20,121,255,0.26);
    }
    .footer {
        margin-top: 2.6rem;
        padding: 1.2rem;
        border-top: 1px solid var(--border);
        background: rgba(255,255,255,0.72);
        border-radius: 1rem;
        color: var(--muted);
        text-align: center;
    }
    @keyframes rise {
        from { opacity: 0; transform: translateY(12px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @media (max-width: 760px) {
        .block-container { padding: 1rem 0.8rem 2.2rem; }
        .hero { min-height: 590px; padding: 2.2rem 1.35rem; }
        .hero-pills { gap: 0.42rem; }
        .hero-pill { font-size: 0.72rem; }
        .hero h1 { font-size: 2.85rem; }
        .hero-tagline { font-size: 1.1rem; }
        .road-visual { width: 185px; right: 1rem; bottom: 1rem; }
        .page-title { font-size: 1.75rem; }
        [data-testid="stMetric"] { padding: 0.85rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_reports() -> list[dict[str, object]]:
    """Load reports with one actionable database error."""
    try:
        return backend.list_reports()
    except sqlite3.Error:
        st.error("Saved reports are unavailable. Please try again.")
        return []


def build_dashboard_chart_data(
    reports: list[dict[str, object]],
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Build chart rows with every required label and dynamic database counts."""
    issue_counts = {
        issue_type: 0
        for _, issue_type in ISSUE_CHART_LABELS
        if issue_type is not None
    }
    severity_counts = {
        severity: 0
        for _, severity in SEVERITY_CHART_LABELS
    }

    for report in reports:
        issue_type = report.get("issue_type")
        if issue_type in issue_counts:
            issue_counts[issue_type] += 1

        severity = report.get("severity")
        if severity in severity_counts:
            severity_counts[severity] += 1
        else:
            severity_counts["uncertain"] += 1

    issue_chart_data = [
        {"Road issue": label, "Reports": issue_counts.get(issue_type, 0)}
        for label, issue_type in ISSUE_CHART_LABELS
    ]
    severity_chart_data = [
        {"Severity": label, "Reports": severity_counts[severity]}
        for label, severity in SEVERITY_CHART_LABELS
    ]
    return issue_chart_data, severity_chart_data


def set_active_page(page_name: str) -> None:
    """Set the sidebar radio value from a button callback."""
    st.session_state.active_page = page_name


def navigate_to(page_name: str) -> None:
    """Queue a page change before the sidebar radio is instantiated."""
    st.session_state.pending_navigation = page_name
    st.rerun()


def render_sidebar() -> str:
    """Render the logo and consistent navigation."""
    st.sidebar.markdown(
        """
        <div class="logo">
            <div class="logo-mark">
                <svg viewBox="0 0 44 44" width="28" height="28"
                     aria-hidden="true">
                    <path d="M13 37 C19 27 20 18 22 7" fill="none"
                          stroke="#ffffff" stroke-width="8"
                          stroke-linecap="round"/>
                    <path d="M13 37 C19 27 20 18 22 7" fill="none"
                          stroke="#19d3c5" stroke-width="2"
                          stroke-dasharray="4 4"/>
                </svg>
            </div>
            <div><strong>ROAD EYE</strong><span>SMART ROAD INTELLIGENCE</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    pending_page = st.session_state.pop("pending_navigation", None)
    if pending_page:
        st.session_state.active_page = pending_page
    if "active_page" not in st.session_state:
        st.session_state.active_page = "Home"
    return st.sidebar.radio(
        "Navigation",
        PAGE_NAMES,
        key="active_page",
        label_visibility="collapsed",
    )


def render_heading(title: str, caption: str) -> None:
    """Render a consistent page heading."""
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-caption">{caption}</div>', unsafe_allow_html=True)


def render_footer() -> None:
    """Render a concise project footer."""
    st.markdown(
        """
        <div class="footer">
            ROAD EYE · Reviewable AI-assisted road evidence ·
            Not an official inspection or enforcement service
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_home() -> None:
    """Render the premium landing page."""
    st.markdown(
        """
        <section class="hero">
            <div class="eyebrow">ROAD EYE · Smart-road intelligence</div>
            <h1>ROAD EYE</h1>
            <div class="hero-tagline">
                See the Road. Detect the Risk. Build a Safer Tomorrow.
            </div>
            <p>
                ROAD EYE helps teams organize visible road evidence, review
                AI-assisted analysis, and keep report history clear for manual
                follow-up. Every result remains reviewable and non-authoritative.
            </p>
            <div class="hero-pills">
                <span class="hero-pill">AI-assisted evidence</span>
                <span class="hero-pill">Database-backed reports</span>
                <span class="hero-pill">Manual review by design</span>
            </div>
            <svg class="road-visual" viewBox="0 0 270 150" aria-hidden="true">
                <path d="M42 145 C88 91 95 51 105 4" fill="none"
                      stroke="#19d3c5" stroke-width="58"
                      stroke-linecap="round"/>
                <path d="M42 145 C88 91 95 51 105 4" fill="none"
                      stroke="#ffffff" stroke-width="3"
                      stroke-dasharray="14 15"/>
                <circle cx="212" cy="48" r="11" fill="#1479ff"/>
                <path d="M184 38 h62 M194 25 h42 M204 12 h22"
                      stroke="#19d3c5" stroke-width="4"
                      stroke-linecap="round"/>
            </svg>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    st.button(
        "Get Started",
        type="primary",
        width="stretch",
        on_click=set_active_page,
        args=("Report a Road",),
    )

    st.write("")
    feature_columns = st.columns(3)
    features = [
        ("01", "Image intelligence", "Review AI-assisted evidence from road images."),
        ("02", "Structured reports", "Keep category, severity, location, and status clear."),
        ("03", "Manual control", "No report is official or automatically actionable."),
    ]
    for column, (number, title, text) in zip(feature_columns, features):
        with column:
            st.markdown(
                f"""
                <div class="premium-card">
                    <div class="feature-icon">{number}</div>
                    <div class="card-kicker">{title}</div>
                    <p>{text}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    reports = get_reports()
    summary = backend.summarize_dashboard(reports)
    st.write("")
    st.subheader("Live project snapshot")
    st.caption("Values are read from the existing SQLite database.")
    total_column, pending_column, resolved_column = st.columns(3)
    total_column.metric("Total reports", summary["total"])
    pending_column.metric("Pending reports", summary["pending"])
    resolved_column.metric("Resolved reports", summary["resolved"])
    render_footer()


def render_dashboard() -> None:
    """Render database-backed KPIs and charts."""
    render_heading(
        "Smart Road Dashboard",
        "A live overview of reports stored in the existing Road Eye database.",
    )
    reports = get_reports()
    summary = backend.summarize_dashboard(reports)
    potholes = sum(
        1 for report in reports if report["issue_type"] == "pothole"
    )
    damaged_roads = sum(
        1
        for report in reports
        if report["issue_type"] in {"cracked_surface", "damaged_surface"}
    )

    columns = st.columns(4)
    metrics = [
        ("Total reports", summary["total"]),
        ("Potholes", potholes),
        ("Damaged roads", damaged_roads),
        ("Pending reports", summary["pending"]),
    ]
    for column, (label, value) in zip(columns, metrics):
        column.metric(label, value)

    issue_chart_data, severity_chart_data = build_dashboard_chart_data(reports)

    chart_column, severity_column = st.columns(2)
    with chart_column:
        st.subheader("Road issue distribution")
        st.bar_chart(
            issue_chart_data,
            x="Road issue",
            y="Reports",
            x_label="Report count",
            y_label="Road issue",
            color="#1479ff",
            horizontal=True,
            sort=False,
            height=390,
        )
    with severity_column:
        st.subheader("Severity distribution")
        st.bar_chart(
            severity_chart_data,
            x="Severity",
            y="Reports",
            x_label="Report count",
            y_label="Severity",
            color="#19d3c5",
            horizontal=True,
            sort=False,
            height=390,
        )

    if not reports:
        st.info("No reports yet. Complete a road inspection to begin.")
        return

    st.subheader("Recent reports")
    for report in reports[:4]:
        with st.container(border=True):
            st.markdown(
                f"**Report #{report['id']} · "
                f"{report['issue_type'].replace('_', ' ').title()}**"
            )
            st.write(report["description"])
            st.caption(
                f"{report['severity'].title()} severity · "
                f"{report['status'].title()} · {report['created_at']}"
            )


def show_image_preview(uploaded_image: object) -> bool:
    """Validate a readable JPEG/PNG and display its preview."""
    if uploaded_image is None:
        return False
    try:
        with Image.open(BytesIO(uploaded_image.getvalue())) as image:
            image_format = image.format
            image.verify()
        if image_format not in {"JPEG", "PNG"}:
            raise UnidentifiedImageError
    except (UnidentifiedImageError, OSError):
        st.error("The uploaded file is not a readable JPEG or PNG image.")
        return False
    st.image(
        uploaded_image.getvalue(),
        caption=f"Preview: {uploaded_image.name}",
        width="stretch",
    )
    return True


def render_report_a_road() -> None:
    """Collect evidence and run the existing AI analysis."""
    render_heading(
        "Report a Road",
        "Upload a road image, describe visible evidence, and provide coordinates.",
    )
    st.markdown(
        '<div class="caution">Use public or synthetic data only. '
        "Do not upload identifiable people, vehicle plates, or private images.</div>",
        unsafe_allow_html=True,
    )
    st.write("")

    uploaded_image = st.file_uploader(
        "Drag and drop a road image here or browse",
        type=["jpg", "jpeg", "png"],
        help="JPEG or PNG, maximum 5 MB.",
        key="inspection_image",
    )
    preview_ready = show_image_preview(uploaded_image)
    description = st.text_area(
        "Visible road evidence *",
        max_chars=backend.MAX_DESCRIPTION_LENGTH,
        placeholder="Describe only what is visible in the image.",
        key="inspection_description",
    )
    latitude_column, longitude_column = st.columns(2)
    with latitude_column:
        latitude = st.number_input(
            "Latitude *",
            min_value=-90.0,
            max_value=90.0,
            value=None,
            format="%0.6f",
            key="inspection_latitude",
        )
    with longitude_column:
        longitude = st.number_input(
            "Longitude *",
            min_value=-180.0,
            max_value=180.0,
            value=None,
            format="%0.6f",
            key="inspection_longitude",
        )

    if not st.button(
        "Analyze Road",
        type="primary",
        width="stretch",
        key="analyze_road",
    ):
        return

    image_data = uploaded_image.getvalue() if uploaded_image else None
    image_mime_type = uploaded_image.type if uploaded_image else None
    errors = backend.validate_report_input(
        "uncertain",
        description,
        "uncertain",
        latitude,
        longitude,
        image_data,
        image_mime_type,
        require_image=True,
    )
    if errors:
        st.error("Please fix the following: " + " ".join(errors))
        return
    if not preview_ready:
        return

    analysis_fallback = False
    try:
        with st.spinner("Analyzing road image..."):
            analysis = ai.analyze_road_image(
                image_data,
                image_mime_type,
                description,
            )
    except (ai.GeminiConfigurationError, ai.GeminiServiceError) as error:
        analysis_fallback = True
        analysis = {
            "issue_type": "uncertain",
            "description": description,
            "severity": "uncertain",
            "confidence": None,
        }
        st.warning(
            f"AI analysis unavailable: {error} "
            "The report can be reviewed and submitted as uncertain."
        )

    st.session_state.submitted_report = None
    st.session_state.analysis_result = analysis
    st.session_state.analysis_fallback = analysis_fallback
    st.session_state.analysis_image_data = image_data
    st.session_state.analysis_image_mime = image_mime_type
    st.session_state.analysis_image_name = uploaded_image.name
    st.session_state.analysis_description = description
    st.session_state.analysis_latitude = latitude
    st.session_state.analysis_longitude = longitude
    navigate_to("AI Analysis")


def render_ai_analysis() -> None:
    """Review actual AI output and explicitly submit a report."""
    render_heading(
        "AI Analysis Results",
        "Review actual model output before creating a report.",
    )
    submitted_report = st.session_state.get("submitted_report")
    if submitted_report:
        st.success("Report Submitted Successfully!")
        st.subheader("Submitted report details")
        st.write(f"Report ID: {submitted_report['report_id']}")
        st.write(
            f"Issue: {submitted_report['issue_type'].replace('_', ' ').title()}"
        )
        st.write(f"Severity: {submitted_report['severity'].title()}")
        st.write(f"Description: {submitted_report['description']}")
        st.write(
            f"Location: {submitted_report['latitude']}, "
            f"{submitted_report['longitude']}"
        )
        if submitted_report["confidence"] is not None:
            st.write(
                f"Confidence: {float(submitted_report['confidence']):.0%}"
            )
        return

    analysis = st.session_state.get("analysis_result")
    if not analysis:
        st.info("Complete a Report a Road inspection to view AI analysis results.")
        st.button(
            "Go to Report a Road",
            on_click=set_active_page,
            args=("Report a Road",),
        )
        return

    if st.session_state.get("analysis_fallback"):
        st.warning(
            "AI analysis was unavailable. This result is uncertain and "
            "requires manual review before submission."
        )

    image_data = st.session_state.analysis_image_data
    st.image(
        image_data,
        caption=f"Uploaded image: {st.session_state.analysis_image_name}",
        width="stretch",
    )
    image_column, detail_column = st.columns([1, 2])
    with image_column:
        st.caption(
            f"Image size: {len(image_data) / 1024:.1f} KB · "
            f"Type: {st.session_state.analysis_image_mime}"
        )
    with detail_column:
        st.caption(
            f"Location: {st.session_state.analysis_latitude}, "
            f"{st.session_state.analysis_longitude}"
        )

    st.markdown('<div class="analysis-shell">', unsafe_allow_html=True)
    issue_column, severity_column, confidence_column = st.columns(3)
    issue_column.metric(
        "Detected road problem",
        str(analysis["issue_type"]).replace("_", " ").title(),
    )
    severity = str(analysis["severity"])
    severity_column.metric("Severity", severity.title())
    confidence = analysis["confidence"]
    confidence_column.metric(
        "Confidence",
        f"{float(confidence):.0%}" if confidence is not None else "Not provided",
    )
    st.subheader("Analysis summary")
    st.write(str(analysis["description"]))
    st.caption(
        "This is a reviewable AI suggestion, not an official inspection."
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    if st.button(
        "Submit Report",
        type="primary",
        width="stretch",
        key="submit_analysis_report",
    ):
        try:
            report_id = backend.create_report(
                issue_type=analysis["issue_type"],
                description=st.session_state.analysis_description,
                severity=analysis["severity"],
                latitude=st.session_state.analysis_latitude,
                longitude=st.session_state.analysis_longitude,
                image_data=image_data,
                image_mime_type=st.session_state.analysis_image_mime,
                confidence=confidence,
            )
        except ValueError as error:
            st.error(f"Report submission failed: {error}")
        except sqlite3.Error as error:
            st.error(f"Report submission failed: {error}")
        else:
            st.session_state.submitted_report = {
                "report_id": report_id,
                "issue_type": analysis["issue_type"],
                "description": st.session_state.analysis_description,
                "severity": analysis["severity"],
                "latitude": st.session_state.analysis_latitude,
                "longitude": st.session_state.analysis_longitude,
                "confidence": confidence,
            }
            st.success("Report Submitted Successfully!")
            st.subheader("Submitted report details")
            st.write(f"Report ID: {report_id}")
            st.write(
                f"Issue: {analysis['issue_type'].replace('_', ' ').title()}"
            )
            st.write(f"Severity: {analysis['severity'].title()}")
            st.write(
                f"Description: {st.session_state.analysis_description}"
            )
            st.write(
                f"Location: {st.session_state.analysis_latitude}, "
                f"{st.session_state.analysis_longitude}"
            )
            if confidence is not None:
                st.write(f"Confidence: {float(confidence):.0%}")


def render_reports() -> None:
    """Render searchable and filterable report cards."""
    render_heading(
        "Reports",
        "Search and filter reports from the existing database.",
    )
    reports = get_reports()
    if not reports:
        st.info("No reports have been submitted yet.")
        return

    search_column, category_column, status_column = st.columns([2, 1, 1])
    with search_column:
        search = st.text_input("Search reports", placeholder="Description or ID")
    categories = sorted({report["issue_type"] for report in reports})
    with category_column:
        category = st.selectbox(
            "Issue category",
            ["All"] + [item.replace("_", " ").title() for item in categories],
        )
    with status_column:
        status = st.selectbox("Status", ["All", "Pending", "Resolved"])

    category_lookup = {
        item.replace("_", " ").title(): item for item in categories
    }
    filtered = []
    search_lower = search.strip().lower()
    for report in reports:
        if search_lower and (
            search_lower not in report["description"].lower()
            and search_lower not in str(report["id"])
        ):
            continue
        if category != "All" and report["issue_type"] != category_lookup[category]:
            continue
        if status != "All" and report["status"] != status.lower():
            continue
        filtered.append(report)

    st.caption(f"{len(filtered)} report(s) shown")
    for report in filtered:
        with st.container(border=True):
            st.markdown(
                f"### Report #{report['id']} · "
                f"{report['issue_type'].replace('_', ' ').title()}"
            )
            st.write(report["description"])
            detail_column, status_column = st.columns([3, 1])
            with detail_column:
                st.caption(
                    f"{report['severity'].title()} severity · "
                    f"{report['latitude']}, {report['longitude']} · "
                    f"{report['created_at']}"
                )
            with status_column:
                st.markdown(
                    f'<span class="status status-{report["status"]}">'
                    f'{report["status"]}</span>',
                    unsafe_allow_html=True,
                )
            with st.expander("View report details"):
                st.write(f"Category: {report['issue_type']}")
                st.write(f"Severity: {report['severity']}")
                st.write(f"Status: {report['status']}")
                st.write(f"Confidence: {report['confidence']}")
                st.write(f"Location: {report['latitude']}, {report['longitude']}")


def render_map_view() -> None:
    """Render actual report locations only."""
    render_heading(
        "Map View",
        "Actual report coordinates from the existing database.",
    )
    reports = get_reports()
    if not reports:
        st.info("No report locations are available yet.")
        return
    st.caption(
        "Locations are report coordinates, not verified incident positions."
    )
    st.map(
        [
            {"lat": report["latitude"], "lon": report["longitude"]}
            for report in reports
        ]
    )


def render_about() -> None:
    """Render project objectives, benefits, technology, and team."""
    render_heading(
        "About ROAD EYE",
        "A workshop prototype for visible road-condition reporting.",
    )
    st.markdown(
        """
        <div class="premium-card">
            <div class="card-kicker">Project objective</div>
            <h3>Make visible road evidence easier to organize.</h3>
            <p>
                ROAD EYE combines Streamlit, Gemini image analysis, shared
                backend validation, SQLite persistence, and a local FastAPI
                service. It preserves manual review and safe fallback.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    objective_column, benefit_column = st.columns(2)
    with objective_column:
        st.subheader("Objectives")
        st.write("- Organize road-condition evidence")
        st.write("- Keep AI output reviewable")
        st.write("- Preserve manual report control")
    with benefit_column:
        st.subheader("Benefits")
        st.write("- Clear report history")
        st.write("- Database-backed dashboard")
        st.write("- Safe AI-service fallback")

    st.subheader("Technology stack")
    st.write(
        "Python 3.11+, Streamlit, Gemini-compatible OpenAI client, "
        "python-dotenv, SQLite, FastAPI, and Uvicorn."
    )
    st.subheader("Project team")
    team = [
        ("C.V. Rohini", "Team Lead · AI / Prompt Engineer"),
        ("B. Poojitha Chowdhary", "Backend & Database"),
        ("C. Barghavi", "Frontend & Documentation"),
        ("B. Keerthi", "Testing"),
    ]
    team_columns = st.columns(2)
    for index, (name, role) in enumerate(team):
        with team_columns[index % 2]:
            st.markdown(
                f'<div class="premium-card"><strong>{name}</strong>'
                f"<p>{role}</p></div>",
                unsafe_allow_html=True,
            )

    st.warning(
        "AI output is not an official inspection. Similar-report grouping "
        "is approximate and does not prove duplicate incidents."
    )
    st.caption(
        "FastAPI is local/test-only. SQLite storage is local and may be reset."
    )


def render_ask_road_eye() -> None:
    """Preserve the existing anonymous assistant workflow."""
    render_heading(
        "Ask Road Eye",
        "Use the existing anonymous session and confirmed report workflow.",
    )
    if "anonymous_session_id" not in st.session_state:
        st.session_state.anonymous_session_id = uuid.uuid4().hex

    session_id = st.session_state.anonymous_session_id
    try:
        history = backend.get_chat_history(session_id)
    except sqlite3.Error:
        history = []
        st.error("Chat history is unavailable. Your current draft is still usable.")

    for message in history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input("Ask a road-reporting question")
    if question:
        try:
            backend.save_chat_message(session_id, "user", question)
        except sqlite3.Error:
            st.error("The message could not be saved. Your draft is still available.")
        else:
            st.rerun()

    with st.expander("Save a reviewed report"):
        issue_type = st.selectbox(
            "Issue category",
            [
                "pothole",
                "cracked_surface",
                "damaged_surface",
                "standing_water",
                "debris",
                "faded_markings",
                "other",
                "uncertain",
            ],
        )
        description = st.text_area("Description", key="ask_description")
        latitude = st.number_input(
            "Latitude",
            min_value=-90.0,
            max_value=90.0,
            value=None,
            key="ask_latitude",
        )
        longitude = st.number_input(
            "Longitude",
            min_value=-180.0,
            max_value=180.0,
            value=None,
            key="ask_longitude",
        )
        severity = st.selectbox(
            "Severity",
            ["low", "medium", "high", "uncertain"],
        )
        confirmed = st.checkbox(
            "I reviewed the details and want to save this report"
        )
        if st.button("Save report", key="ask_save"):
            result = ai.execute_save_road_report(
                {
                    "issue_type": issue_type,
                    "description": description,
                    "latitude": latitude,
                    "longitude": longitude,
                    "severity": severity,
                },
                confirmed=confirmed,
            )
            if result["ok"]:
                st.success(f"Report saved with ID {result['report_id']}.")
            else:
                st.error(result["error"])


active_page = render_sidebar()

if active_page == "Home":
    render_home()
elif active_page == "Dashboard":
    render_dashboard()
elif active_page == "Report a Road":
    render_report_a_road()
elif active_page == "AI Analysis":
    render_ai_analysis()
elif active_page == "Reports":
    render_reports()
elif active_page == "Map View":
    render_map_view()
elif active_page == "About Us":
    render_about()
elif active_page == "Ask Road Eye":
    render_ask_road_eye()
