import streamlit as st


from government_rag import (
    load_documents,
    retrieve_documents,
    build_context,
    generate_answer,
    add_document,
    update_document,delete_document
)


ADMIN_PASSWORD = "1234"

st.set_page_config(
    page_title="Government Activity Tracker",
    page_icon="🏛️",
    layout="wide"
)

st.markdown("""
<style>

.stApp {
    background: radial-gradient(circle at 85% 0%, #1a3d2b 0%, #0b1410 45%);
    color: #eef6f0;
}

h1 {
    color: #ffffff !important;
    background: linear-gradient(120deg, #14532d 0%, #1f7a4d 60%, #3f9d6b 100%);
    border-radius: 16px;
    padding: 26px 30px !important;
}

h2, h3, h4 {
    color: #cfe8d8 !important;
}

p, label {
    color: #eef6f0;
}

[data-testid="stSidebar"] {
    background-color: #101d15;
    border-right: 1px solid #3f6b50;
}

[data-testid="stMetric"] {
    background-color: #16241c;
    border: 1px solid #3f6b50;
    border-left: 5px solid #facc15;
    border-radius: 14px;
    padding: 14px 18px;
}

.stButton button,
.stFormSubmitButton button {
    background-color: #1f7a4d;
    color: white;
    border: 1px solid #86efac;
    border-radius: 999px;
    font-weight: bold;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #29975f;
    color: white;
    border: 1px solid #facc15;
}

.stTextInput input,
.stTextArea textarea {
    background-color: #16241c;
    color: white;
}

.stSelectbox div[data-baseweb="select"] {
    background-color: #16241c;
}

</style>
""", unsafe_allow_html=True)

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

with st.sidebar:
    st.markdown("## 🏛️ M2DS SYSTEM")
    st.markdown("---")

    st.markdown("### SYSTEM STATUS")
    st.success("Application running")

    st.markdown("### PROJECT")
    st.write("Local Government Activity Tracker")

    st.markdown("### TECHNOLOGIES")
    st.write("• Apache Kafka")
    st.write("• Python")
    st.write("• Streamlit")
    st.write("• Ollama - Qwen 2.5 1.5B")

    st.markdown("---")

    SelectedPage = st.radio(
        "NAVIGATION",
        [
            "Public Dashboard",
            "Admin Panel"
        ]
    )

    st.markdown("---")
    st.caption("M2 Data Science | IP Paris | 2026–2027")


# PUBLIC DASHBOARD

if SelectedPage == "Public Dashboard":
    st.markdown(
        "<h1 style='color:#b7c9bd;'>"
        "GOVERNMENT ACTIVITY TRACKER"
        "</h1>",
        unsafe_allow_html=True
    )

    st.markdown("### REAL-TIME GOVERNMENT INFORMATION SYSTEM")
    st.markdown("---")

    st.write(
        "Search recent local government announcements, "
        "planning decisions and public services."
    )

    GovernmentDocuments = load_documents()
    NumberOfDocuments = len(GovernmentDocuments)

    FirstCol, SecondCol = st.columns(2)

    with FirstCol:
        st.metric("STORED INFORMATION", NumberOfDocuments)

    with SecondCol:
        st.metric("AI MODEL", "Qwen 2.5 1.5B")

    st.markdown("---")
    st.markdown("## 🔎 ASK THE SYSTEM")

    TimePeriod = st.selectbox(
        "Choose the time period:",
        [
            "Last 24 hours",
            "Last 7 days",
            "Last 30 days",
            "All stored information"
        ]
    )

    if TimePeriod == "Last 24 hours":
        SelectedHours = 24
    elif TimePeriod == "Last 7 days":
        SelectedHours = 168
    elif TimePeriod == "Last 30 days":
        SelectedHours = 720
    else:
        SelectedHours = None

    UserQuestion = st.text_input(
        "Enter your question:",
        placeholder="[ Please write your question or inquiry here ]"
    )

    if st.button("SEARCH GOVERNMENT RECORDS"):
        if UserQuestion.strip() == "":
            st.warning("Please enter a question first.")
        else:
            GovernmentDocuments = load_documents()

            with st.spinner("Searching government information..."):
                SearchResults = retrieve_documents(
                    UserQuestion,
                    GovernmentDocuments,
                    Hours=SelectedHours
                )

            st.markdown("---")
            st.markdown("## 📂 RETRIEVED INFORMATION")

            if len(SearchResults) == 0:
                st.warning(
                    "No relevant information was found "
                    "for this question and time period."
                )
            else:
                if len(SearchResults) == 1:
                    st.success(str(len(SearchResults)) + " relevant information entry found.")
                elif len(SearchResults) > 1:
                    st.success(str(len(SearchResults)) + " relevant information entries found.")

                for GovernmentDocument, DocumentDate in SearchResults:
                    RecordType = GovernmentDocument.get("record_type", "government_update")

                    if RecordType == "background_context":
                        InformationType = "Admin background context"
                    elif RecordType == "project_information":
                        InformationType = "Project information"
                    elif RecordType == "frequently_asked_question":
                        InformationType = "Frequently asked question"
                    else:
                        InformationType = "Government update"

                    with st.container(border=True):
                        st.caption(InformationType.upper())
                        st.subheader(
                            GovernmentDocument.get(
                                "title",
                                GovernmentDocument.get("category", "Government update")
                            )
                        )
                        st.write(GovernmentDocument.get("text", ""))
                        st.caption("Source: " + str(GovernmentDocument.get("source", "Unknown")))
                        st.caption("Category: " + str(GovernmentDocument.get("category", "Unknown")))

                        if GovernmentDocument.get("project"):
                            st.caption("Project: " + GovernmentDocument["project"])

                        if GovernmentDocument.get("status"):
                            st.caption("Status: " + GovernmentDocument["status"])

                        if GovernmentDocument.get("location"):
                            st.caption("Location: " + GovernmentDocument["location"])

                        st.caption("Date added: " + DocumentDate.isoformat())

                Context = build_context(SearchResults)

                st.markdown("---")
                st.markdown("## 🤖 SYSTEM ANSWER")

                with st.spinner("Qwen is preparing your answer..."):
                    GeneratedAnswer = generate_answer(UserQuestion, Context)

                st.info(GeneratedAnswer)


# ADMIN PANEL

elif SelectedPage == "Admin Panel":

    st.markdown("# 🔐 ADMINISTRATION PANEL")
    st.markdown(
        "Manage local government information and additional context."
    )
    st.markdown("---")

    if "editing_document_id" not in st.session_state:
        st.session_state.editing_document_id = None

    if "delete_document_id" not in st.session_state:
        st.session_state.delete_document_id = None

    if not st.session_state.admin_authenticated:

        st.markdown("## Admin Login")

        st.write(
            "Enter the administrator password to access "
            "the information management page."
        )

        with st.form("admin_login_form"):

            EnteredPassword = st.text_input(
                "Administrator password",
                type="password"
            )

            LoginButton = st.form_submit_button(
                "ACCESS ADMIN PANEL"
            )

        if LoginButton:

            if EnteredPassword == ADMIN_PASSWORD:
                st.session_state.admin_authenticated = True
                st.success("Access granted.")
                st.rerun()

            else:
                st.error("Incorrect password.")

    else:

        st.success("Administrator access granted.")

        if st.button("LOG OUT"):

            st.session_state.admin_authenticated = False
            st.session_state.editing_document_id = None
            st.rerun()

        st.markdown("---")

        GovernmentDocuments = load_documents()

        st.metric(
            "TOTAL STORED INFORMATION",
            len(GovernmentDocuments)
        )


        st.markdown("## ➕ ADD NEW INFORMATION")

        st.write(
            "Add government announcements or additional context "
            "that the AI assistant can use when answering questions."
        )

        InformationTypes = [
            "Government update",
            "Background context",
            "Project information",
            "Frequently asked question"
        ]

        Categories = [
            "Transport",
            "Planning",
            "Environment",
            "Public Services",
            "Education",
            "Housing",
            "Budget",
            "Health",
            "Other"
        ]

        Statuses = [
            "Not specified",
            "Proposed",
            "Under discussion",
            "Pending approval",
            "Approved",
            "Rejected",
            "In progress",
            "Completed",
            "Postponed"
        ]

        RecordTypeOptions = {
            "Government update": "government_update",
            "Background context": "background_context",
            "Project information": "project_information",
            "Frequently asked question": "frequently_asked_question"
        }

        with st.form("add_information_form"):

            InformationType = st.selectbox(
                "Type of information",
                InformationTypes
            )

            Title = st.text_input(
                "Title",
                placeholder="Example: Metro 18 transport proposal"
            )

            Category = st.selectbox(
                "Category",
                Categories
            )

            Source = st.text_input(
                "Source",
                value="Admin"
            )

            Project = st.text_input(
                "Related project",
                placeholder="Example: Metro 18"
            )

            Status = st.selectbox(
                "Project or decision status",
                Statuses
            )

            Location = st.text_input(
                "Location",
                placeholder="Example: City centre"
            )

            InformationText = st.text_area(
                "Information / additional context",
                placeholder=(
                    "Enter the information that the AI assistant "
                    "should be able to use..."
                ),
                height=180
            )

            SaveButton = st.form_submit_button(
                "SAVE INFORMATION"
            )

        if SaveButton:

            if Title.strip() == "" or InformationText.strip() == "":

                st.error(
                    "Please enter both a title and the information."
                )

            else:

                SaveSuccessful = add_document(
                    Title=Title.strip(),
                    Source=Source.strip() or "Admin",
                    Category=Category,
                    Text=InformationText.strip(),
                    RecordType=RecordTypeOptions[InformationType],
                    Project=Project.strip(),
                    Status=Status,
                    Location=Location.strip()
                )

                if SaveSuccessful:

                    st.success(
                        "Information successfully saved."
                    )
                    st.rerun()

                else:

                    st.error(
                        "The information could not be saved."
                    )


        st.markdown("---")
        st.markdown("## 📚 INFORMATION MANAGEMENT")

        GovernmentDocuments = load_documents()

        LeftColumn, RightColumn = st.columns([2, 3])

        # LEFT COLUMN: SEARCH AND SELECT INFORMATION

        with LeftColumn:

            st.markdown("### STORED INFORMATION")

            SearchText = st.text_input(
                "Search information",
                placeholder="Search by title, project or text...",
                key="admin_search"
            )

            FilterCategory = st.selectbox(
                "Filter by category",
                [
                    "All categories",
                    "Transport",
                    "Planning",
                    "Environment",
                    "Public Services",
                    "Education",
                    "Housing",
                    "Budget",
                    "Health",
                    "Other"
                ],
                key="admin_category_filter"
            )

            FilteredDocuments = []

            for Document in GovernmentDocuments:

                DocumentText = (
                    str(Document.get("title", "")) + " " +
                    str(Document.get("project", "")) + " " +
                    str(Document.get("text", "")) + " " +
                    str(Document.get("source", ""))
                ).lower()

                MatchesSearch = (
                    SearchText.lower() in DocumentText
                )

                MatchesCategory = (
                    FilterCategory == "All categories"
                    or Document.get("category") == FilterCategory
                )

                if MatchesSearch and MatchesCategory:
                    FilteredDocuments.append(Document)

            st.caption(
                str(len(FilteredDocuments)) +
                " information entries found"
            )

            if not FilteredDocuments:

                st.info("No matching information found.")

            else:

                for Document in reversed(FilteredDocuments):

                    DocumentID = Document.get("id")

                    with st.container(border=True):

                        st.write(
                            "**" + Document.get(
                                "title",
                                "Untitled information"
                            ) + "**"
                        )

                        st.caption("ID: " + str(DocumentID))

                        st.caption(Document.get("category", "Unknown"))

                                          #st.caption(Document.get("text")

                        FirstButtonColumn, SecondButtonColumn, ThirdButtonColumn = st.columns(3)

                        with FirstButtonColumn:

                            st.caption(Document.get("text"))

                        with SecondButtonColumn:

                            if st.button("🗑️",key="delete_" + str(Document["id"])):
                                st.session_state.delete_document_id = DocumentID
                                st.rerun()

                        with ThirdButtonColumn:

                            if st.button(
                                "✏️",
                                key="select_" + str(DocumentID),
                                help="Edit this information"
                            ):

                                st.session_state.editing_document_id = DocumentID
                                st.rerun()

                        if st.session_state.delete_document_id == DocumentID:

                                st.warning("Are you sure you want to delete this information?")

                                ConfirmColumn, CancelColumn = st.columns(2)

                                with ConfirmColumn:

                                    if st.button("Confirm deletion"):

                                        Success = delete_document(
                                            st.session_state.delete_document_id
                                        )

                                        if Success:
                                            st.success("Information deleted successfully.")

                                        st.session_state.delete_document_id = None
                                        st.rerun()

                                with CancelColumn:

                                    if st.button("Cancel deletion"):

                                        st.session_state.delete_document_id = None
                                        st.rerun()

        # RIGHT COLUMN: EDIT SELECTED INFORMATION

        with RightColumn:

            st.markdown("### ✏️ EDIT INFORMATION")

            EditingID = st.session_state.editing_document_id

            if EditingID is None:

                st.info(
                    "Select an information entry from the left "
                    "to edit it here."
                )

            else:

                SelectedDocument = None

                for Document in GovernmentDocuments:

                    if str(Document.get("id")) == str(EditingID):
                        SelectedDocument = Document
                        break

                if SelectedDocument is None:

                    st.warning("The selected information no longer exists.")

                    st.session_state.editing_document_id = None

                else:

                    st.caption("Editing entry ID: " + str(EditingID))

                    InformationTypes = [
                        "Government update",
                        "Background context",
                        "Project information",
                        "Frequently asked question"
                    ]

                    Categories = [
                        "Transport",
                        "Planning",
                        "Environment",
                        "Public Services",
                        "Education",
                        "Housing",
                        "Budget",
                        "Health",
                        "Other"
                    ]

                    Statuses = [
                        "Not specified",
                        "Proposed",
                        "Under discussion",
                        "Pending approval",
                        "Approved",
                        "Rejected",
                        "In progress",
                        "Completed",
                        "Postponed"
                    ]

                    RecordTypeOptions = {
                        "Government update": "government_update",
                        "Background context": "background_context",
                        "Project information": "project_information",
                        "Frequently asked question": "frequently_asked_question"
                    }

                    ReverseRecordTypes = {
                        "government_update": "Government update",
                        "background_context": "Background context",
                        "project_information": "Project information",
                        "frequently_asked_question": "Frequently asked question"
                    }

                    CurrentRecordType = SelectedDocument.get(
                        "record_type",
                        "government_update"
                    )

                    CurrentInformationType = ReverseRecordTypes.get(
                        CurrentRecordType,
                        "Government update"
                    )

                    CurrentCategory = SelectedDocument.get(
                        "category",
                        "Other"
                    )

                    if CurrentCategory not in Categories:
                        CurrentCategory = "Other"

                    CurrentStatus = SelectedDocument.get(
                        "status",
                        "Not specified"
                    )

                    if CurrentStatus not in Statuses:
                        CurrentStatus = "Not specified"

                    with st.form("edit_information_form"):

                        EditInformationType = st.selectbox(
                            "Type of information",
                            InformationTypes,
                            index=InformationTypes.index(
                                CurrentInformationType
                            )
                        )

                        EditTitle = st.text_input("Title",value=SelectedDocument.get("title", ""))

                        EditCategory = st.selectbox(
                            "Category",
                            Categories,
                            index=Categories.index(CurrentCategory)
                        )

                        EditSource = st.text_input("Source",value=SelectedDocument.get("source", ""))

                        EditProject = st.text_input("Related project",value=SelectedDocument.get("project", ""))

                        EditStatus = st.selectbox(
                            "Project or decision status",
                            Statuses,
                            index=Statuses.index(CurrentStatus)
                        )

                        EditLocation = st.text_input("Location",value=SelectedDocument.get("location", ""))

                        EditText = st.text_area(
                            "Information / additional context",
                            value=SelectedDocument.get("text", ""),
                            height=200
                        )

                        SaveChangesButton = st.form_submit_button("💾 SAVE CHANGES",use_container_width=True)

                    if SaveChangesButton:

                        if (
                            EditTitle.strip() == ""
                            or EditText.strip() == ""
                        ):

                            st.error(
                                "Please enter both a title and information."
                            )

                        else:

                            UpdateSuccessful = update_document(
                                DocumentID=EditingID,
                                Title=EditTitle.strip(),
                                Source=EditSource.strip() or "Admin",
                                Category=EditCategory,
                                Text=EditText.strip(),
                                RecordType=RecordTypeOptions[
                                    EditInformationType
                                ],
                                Project=EditProject.strip(),
                                Status=EditStatus,
                                Location=EditLocation.strip()
                            )

                            if UpdateSuccessful:

                                st.session_state.editing_document_id = None

                                st.success("Information successfully updated.")

                                st.rerun()

                            else:

                                st.error("The information could not be updated.")

                    if st.button(
                        "CANCEL EDITING",
                        use_container_width=True
                    ):

                        st.session_state.editing_document_id = None
                        st.rerun()




# Footer
st.markdown("---")

st.markdown(
    """
    <p style='text-align:center; color:#718477;'>
    M2DS SYSTEM | LOCAL GOVERNMENT INTELLIGENCE DASHBOARD
    </p>
    """,
    unsafe_allow_html=True
)