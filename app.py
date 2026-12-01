
import streamlit as st
import pandas as pd
from datetime import date, datetime, timedelta

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Study Planner Agent",
    page_icon="📚",
    layout="wide"
)

# --------------------------------------------------
# PURPLE THEME
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #F7F3FF;
}

[data-testid="stSidebar"] {
    background-color: #E9DFFF;
}

h1, h2, h3 {
    color: #54258A;
}

.stButton button {
    background: linear-gradient(90deg, #7139B5, #9B65D6);
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

.stButton button:hover {
    color: white;
    border: 1px solid #54258A;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E2D5F5;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# INITIAL DATA
# --------------------------------------------------

if "subjects" not in st.session_state:
    st.session_state.subjects = pd.DataFrame([
        {
            "Subject": "Artificial Intelligence",
            "Difficulty": "Hard",
            "Days Left": 5,
            "Progress": 20,
            "Importance": 5
        },
        {
            "Subject": "Python",
            "Difficulty": "Medium",
            "Days Left": 10,
            "Progress": 40,
            "Importance": 4
        },
        {
            "Subject": "Database Management",
            "Difficulty": "Easy",
            "Days Left": 15,
            "Progress": 60,
            "Importance": 3
        }
    ])

if "tasks" not in st.session_state:
    st.session_state.tasks = pd.DataFrame(
        columns=["Task", "Subject", "Due Date", "Status"]
    )

if "sessions" not in st.session_state:
    st.session_state.sessions = pd.DataFrame(
        columns=["Date", "Subject", "Duration", "Notes"]
    )

if "plan" not in st.session_state:
    st.session_state.plan = pd.DataFrame()


# --------------------------------------------------
# AI STUDY PLANNING AGENT
# --------------------------------------------------

def intelligent_agent(subjects, available_hours):

    if subjects.empty:
        return pd.DataFrame()

    result = subjects.copy()

    difficulty_values = {
        "Easy": 1,
        "Medium": 2,
        "Hard": 3
    }

    result["Difficulty Score"] = (
        result["Difficulty"].map(difficulty_values).fillna(2)
    )

    result["Days Left"] = pd.to_numeric(
        result["Days Left"], errors="coerce"
    ).fillna(1).clip(lower=1)

    result["Progress"] = pd.to_numeric(
        result["Progress"], errors="coerce"
    ).fillna(0).clip(0, 100)

    result["Importance"] = pd.to_numeric(
        result["Importance"], errors="coerce"
    ).fillna(1).clip(1, 5)

    result["Urgency"] = 10 / result["Days Left"]

    result["Remaining Work"] = (
        100 - result["Progress"]
    ) / 10

    result["Priority"] = (
        result["Difficulty Score"] * 2
        + result["Urgency"] * 2
        + result["Remaining Work"]
        + result["Importance"]
    )

    total_priority = result["Priority"].sum()

    if total_priority > 0:
        result["Allocated Hours"] = (
            result["Priority"] / total_priority
        ) * available_hours
    else:
        result["Allocated Hours"] = 0

    result["Allocated Hours"] = result["Allocated Hours"].round(2)

    result = result.sort_values(
        by="Priority", ascending=False
    ).reset_index(drop=True)

    return result


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("📚 Study Planner")
st.sidebar.caption("Your personal AI study assistant")

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "📚 Courses / Subjects",
        "📝 Tasks",
        "⏰ Study Sessions",
        "📅 Timetable",
        "📊 Progress Tracker"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("⚙️ Study Settings")

available_hours = st.sidebar.slider(
    "Daily study hours",
    min_value=1,
    max_value=12,
    value=6
)

st.sidebar.info(
    "Choose the number of hours you can study every day."
)

st.sidebar.divider()
st.sidebar.caption("AI Study Planner Agent | BTAM531")


# --------------------------------------------------
# GENERATE STUDY PLAN
# --------------------------------------------------

plan = intelligent_agent(
    st.session_state.subjects,
    available_hours
)

st.session_state.plan = plan


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "🏠 Dashboard":

    st.title("🏠 Dashboard")
    st.write("Welcome to your AI Study Planner!")

    st.subheader("Your Study Overview")

    subjects = st.session_state.subjects
    tasks = st.session_state.tasks
    sessions = st.session_state.sessions

    total_subjects = len(subjects)

    if total_subjects > 0:
        average_progress = pd.to_numeric(
            subjects["Progress"], errors="coerce"
        ).fillna(0).mean()
    else:
        average_progress = 0

    completed_tasks = (
        (tasks["Status"] == "Completed").sum()
        if not tasks.empty else 0
    )

    total_study_hours = (
        pd.to_numeric(
            sessions["Duration"], errors="coerce"
        ).fillna(0).sum()
        if not sessions.empty else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Subjects", total_subjects)
    c2.metric("Average Progress", f"{average_progress:.1f}%")
    c3.metric("Completed Tasks", completed_tasks)
    c4.metric("Study Hours", f"{total_study_hours:.1f}")

    st.divider()

    st.subheader("📌 Today's Study Recommendations")

    if not plan.empty:
        st.dataframe(
            plan[["Subject", "Priority", "Allocated Hours"]],
            use_container_width=True,
            hide_index=True
        )

        top_subject = plan.iloc[0]["Subject"]

        st.success(
            f"AI Agent Recommendation: Give first priority to {top_subject}."
        )
    else:
        st.info("Add subjects to receive study recommendations.")

    st.subheader("📈 Subject Progress")

    if not subjects.empty:
        for _, row in subjects.iterrows():
            st.write(
                f"**{row['Subject']} - {row['Progress']}%**"
            )
            st.progress(
                int(row["Progress"]) / 100
            )


# --------------------------------------------------
# COURSES / SUBJECTS
# --------------------------------------------------

elif page == "📚 Courses / Subjects":

    st.title("📚 Courses / Subjects")

    st.write(
        "Add your subjects and update their difficulty, progress and importance."
    )

    edited_subjects = st.data_editor(
        st.session_state.subjects,
        num_rows="dynamic",
        use_container_width=True,
        key="subjects_editor",
        column_config={
            "Difficulty": st.column_config.SelectboxColumn(
                "Difficulty",
                options=["Easy", "Medium", "Hard"]
            ),
            "Days Left": st.column_config.NumberColumn(
                "Days Left",
                min_value=1
            ),
            "Progress": st.column_config.NumberColumn(
                "Progress (%)",
                min_value=0,
                max_value=100
            ),
            "Importance": st.column_config.NumberColumn(
                "Importance (1-5)",
                min_value=1,
                max_value=5
            )
        }
    )

    if st.button("💾 Save Subject Details"):
        st.session_state.subjects = edited_subjects.copy()
        st.success("Subject details saved successfully!")
        st.rerun()

    st.divider()

    st.subheader("🤖 AI Priority Analysis")

    plan = intelligent_agent(
        st.session_state.subjects,
        available_hours
    )

    if not plan.empty:
        st.dataframe(
            plan[[
                "Subject",
                "Difficulty",
                "Days Left",
                "Progress",
                "Priority",
                "Allocated Hours"
            ]],
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# TASKS
# --------------------------------------------------

elif page == "📝 Tasks":

    st.title("📝 My Tasks")

    st.write("Add assignments, revisions and other study tasks.")

    with st.form("add_task_form"):

        task_name = st.text_input("Task Name")

        subject_options = (
            st.session_state.subjects["Subject"].dropna().tolist()
            if not st.session_state.subjects.empty
            else []
        )

        task_subject = st.selectbox(
            "Select Subject",
            ["General"] + subject_options
        )

        due_date = st.date_input("Due Date", value=date.today())

        submitted = st.form_submit_button("➕ Add Task")

        if submitted:

            if task_name.strip():

                new_task = pd.DataFrame([{
                    "Task": task_name,
                    "Subject": task_subject,
                    "Due Date": str(due_date),
                    "Status": "Pending"
                }])

                st.session_state.tasks = pd.concat(
                    [st.session_state.tasks, new_task],
                    ignore_index=True
                )

                st.success("Task added successfully!")

            else:
                st.warning("Please enter a task name.")

    st.divider()

    st.subheader("📋 Your Task List")

    if not st.session_state.tasks.empty:

        edited_tasks = st.data_editor(
            st.session_state.tasks,
            num_rows="dynamic",
            use_container_width=True,
            key="tasks_editor",
            column_config={
                "Status": st.column_config.SelectboxColumn(
                    "Status",
                    options=["Pending", "In Progress", "Completed"]
                )
            }
        )

        if st.button("💾 Save Task Changes"):
            st.session_state.tasks = edited_tasks.copy()
            st.success("Tasks updated!")
            st.rerun()

        st.download_button(
            "⬇️ Download Tasks",
            st.session_state.tasks.to_csv(index=False),
            "my_tasks.csv",
            "text/csv"
        )

    else:
        st.info("No tasks added yet. Add your first task above.")


# --------------------------------------------------
# STUDY SESSIONS
# --------------------------------------------------

elif page == "⏰ Study Sessions":

    st.title("⏰ Study Sessions")

    st.write("Record the time you spend studying each subject.")

    subject_options = (
        st.session_state.subjects["Subject"].dropna().tolist()
        if not st.session_state.subjects.empty
        else []
    )

    if not subject_options:
        subject_options = ["General"]

    with st.form("session_form"):

        session_subject = st.selectbox(
            "Subject",
            subject_options
        )

        duration = st.number_input(
            "Study Duration (hours)",
            min_value=0.25,
            max_value=24.0,
            value=1.0,
            step=0.25
        )

        session_notes = st.text_area(
            "What did you study?"
        )

        session_submit = st.form_submit_button(
            "➕ Save Study Session"
        )

        if session_submit:

            new_session = pd.DataFrame([{
                "Date": str(date.today()),
                "Subject": session_subject,
                "Duration": duration,
                "Notes": session_notes
            }])

            st.session_state.sessions = pd.concat(
                [st.session_state.sessions, new_session],
                ignore_index=True
            )

            st.success("Study session saved!")

    st.divider()

    st.subheader("📖 Study History")

    if not st.session_state.sessions.empty:

        st.dataframe(
            st.session_state.sessions,
            use_container_width=True,
            hide_index=True
        )

        total_hours = pd.to_numeric(
            st.session_state.sessions["Duration"],
            errors="coerce"
        ).fillna(0).sum()

        st.metric("Total Study Hours", f"{total_hours:.2f} hours")

        st.download_button(
            "⬇️ Download Study History",
            st.session_state.sessions.to_csv(index=False),
            "study_sessions.csv",
            "text/csv"
        )

    else:
        st.info("No study sessions recorded yet.")


# --------------------------------------------------
# TIMETABLE
# --------------------------------------------------

elif page == "📅 Timetable":

    st.title("📅 AI Generated Timetable")

    st.write(
        f"Your timetable is generated using {available_hours} available study hours."
    )

    plan = intelligent_agent(
        st.session_state.subjects,
        available_hours
    )

    if not plan.empty:

        current_time = datetime.combine(
            date.today(),
            datetime.strptime("09:00", "%H:%M").time()
        )

        timetable_rows = []

        for _, row in plan.iterrows():

            hours = float(row["Allocated Hours"])

            if hours <= 0:
                continue

            start_time = current_time
            end_time = start_time + timedelta(hours=hours)

            timetable_rows.append({
                "Subject": row["Subject"],
                "Start Time": start_time.strftime("%I:%M %p"),
                "End Time": end_time.strftime("%I:%M %p"),
                "Duration": f"{hours:.2f} hours"
            })

            current_time = end_time + timedelta(minutes=15)

        timetable = pd.DataFrame(timetable_rows)

        st.subheader("🕘 Your Daily Schedule")

        st.dataframe(
            timetable,
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "A 15-minute break is included between study sessions."
        )

        st.download_button(
            "⬇️ Download Timetable",
            timetable.to_csv(index=False),
            "AI_study_timetable.csv",
            "text/csv"
        )

    else:
        st.warning("Please add subjects to generate your timetable.")


# --------------------------------------------------
# PROGRESS TRACKER
# --------------------------------------------------

elif page == "📊 Progress Tracker":

    st.title("📊 Progress Tracker")

    st.write("Track your preparation progress subject by subject.")

    subjects = st.session_state.subjects

    if not subjects.empty:

        for index, row in subjects.iterrows():

            progress = int(row["Progress"])

            st.subheader(row["Subject"])

            st.progress(progress / 100)

            st.write(f"Completed: {progress}%")
            st.write(f"Remaining: {100 - progress}%")

        st.divider()

        st.subheader("📈 Overall Performance")

        average_progress = pd.to_numeric(
            subjects["Progress"], errors="coerce"
        ).fillna(0).mean()

        st.metric(
            "Overall Subject Progress",
            f"{average_progress:.1f}%"
        )

        chart_data = subjects[
            ["Subject", "Progress"]
        ].set_index("Subject")

        st.bar_chart(chart_data)

    else:
        st.info("Add subjects to track your progress.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AI Study Planner Agent | Python + Streamlit + Pandas | BTAM531 CIA-3"
)
