
import requests
import streamlit as st


API_BASE_URL = "http://127.0.0.1:8000/api/v1"

st.set_page_config(
    page_title="Document Q&A Assistant",
    page_icon="📚",
    layout="wide"
)


# -------------------- SESSION STATE --------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "documents" not in st.session_state:
    st.session_state.documents = []


# -------------------- API FUNCTIONS --------------------

def get_documents():
    try:
        response = requests.get(
            f"{API_BASE_URL}/documents",
            timeout=30
        )
        response.raise_for_status()
        return response.json().get("documents", [])

    except requests.RequestException as error:
        st.error(f"Could not fetch documents: {error}")
        return []


def upload_documents(files):
    uploaded_count = 0

    for file in files:
        try:
            response = requests.post(
                f"{API_BASE_URL}/documents/upload",
                files={
                    "file": (
                        file.name,
                        file.getvalue(),
                        "application/pdf"
                    )
                },
                timeout=300
            )

            response.raise_for_status()
            uploaded_count += 1

        except requests.RequestException as error:
            st.error(f"Failed to upload {file.name}: {error}")

    return uploaded_count


def delete_document(document_id):
    response = requests.delete(
        f"{API_BASE_URL}/documents/{document_id}",
        timeout=60
    )
    response.raise_for_status()


def ask_question(question):
    response = requests.post(
        f"{API_BASE_URL}/chat/ask",
        json={"question": question},
        timeout=180
    )

    response.raise_for_status()
    return response.json()


# -------------------- SIDEBAR --------------------

with st.sidebar:
    st.title("📚 Document Manager")

    st.subheader("Upload PDFs")

    uploaded_files = st.file_uploader(
        "Select one or more PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button(
        "Upload Documents",
        disabled=not uploaded_files,
        use_container_width=True
    ):
        with st.spinner("Uploading and processing documents..."):
            count = upload_documents(uploaded_files)

        if count:
            st.success(f"{count} document(s) uploaded successfully.")

        st.rerun()

    st.divider()

    st.subheader("Available Documents")

    documents = get_documents()
    st.session_state.documents = documents

    if documents:
        st.caption(f"{len(documents)} document(s) available")

        for document in documents:
            with st.container(border=True):
                st.write(f"📄 **{document['filename']}**")

                st.caption(
                    f"Uploaded: {document['created_at']}"
                )

                if st.button(
                    "Delete",
                    key=f"delete_{document['document_id']}",
                    use_container_width=True
                ):
                    try:
                        delete_document(document["document_id"])
                        st.success("Document deleted.")
                        st.rerun()

                    except requests.RequestException as error:
                        st.error(f"Deletion failed: {error}")

    else:
        st.info("No documents uploaded yet.")


# -------------------- MAIN CHAT INTERFACE --------------------

st.title("🤖 Document Q&A Assistant")

st.write(
    "Ask questions about your uploaded PDF documents. "
    "The AI searches across all available documents to find relevant answers."
)

st.divider()

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            with st.expander("View Sources"):
                for source in message["sources"]:
                    st.write(
                        f"📄 {source['filename']} — Page {source['page']}"
                    )


# Chat input
question = st.chat_input(
    "Ask a question about your documents..."
)

if question:
    if not documents:
        st.warning("Please upload at least one PDF document first.")

    else:
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Searching documents and generating answer..."):
                try:
                    result = ask_question(question)

                    answer = result["answer"]
                    sources = result.get("sources", [])

                    st.markdown(answer)

                    if sources:
                        with st.expander("View Sources"):
                            for source in sources:
                                st.write(
                                    f"📄 {source['filename']} — "
                                    f"Page {source['page']}"
                                )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except requests.RequestException as error:
                    st.error(f"Could not generate answer: {error}")

                except Exception as error:
                    st.error(f"Unexpected error: {error}")


# -------------------- CLEAR CHAT --------------------

if st.session_state.messages:
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()
