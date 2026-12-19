import os
import requests
import streamlit as st
import streamlit.components.v1 as components
import uuid

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000/api/v1"
)

STT_WS_URL = os.getenv(
    "STT_WS_URL",
    API_BASE_URL.replace("http", "ws", 1) + "/chat/stt-stream"
)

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

if "thread_id" not in st.session_state:

    existing_thread_id = st.query_params.get("thread_id")

    if existing_thread_id:
        st.session_state.thread_id = existing_thread_id

    else:
        st.session_state.thread_id = str(uuid.uuid4())

        st.query_params["thread_id"] = st.session_state.thread_id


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
        json={
            "question": question,
            "thread_id": st.session_state.thread_id
        },
        timeout=180
    )

    response.raise_for_status()
    return response.json()


def generate_speech(text, language_code):
    response = requests.post(
        f"{API_BASE_URL}/chat/tts",
        json={
            "text": text,
            "language_code": language_code
        },
        timeout=180
    )

    response.raise_for_status()
    return response.content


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


    # -------------------- VOICE LANGUAGE --------------------

    st.divider()

    st.subheader("🔊 Voice Language")

    language_options = {
        "English": "en-IN",
        "Hindi": "hi-IN",
        "Bengali": "bn-IN"
    }

    selected_language = st.selectbox(
        "Used for the live mic and spoken answers",
        options=list(language_options.keys())
    )

    tts_language = language_options[selected_language]

    # -------------------- CLEAR CHAT --------------------

    st.divider()

    if st.session_state.messages and st.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.messages = []

        st.session_state.thread_id = str(uuid.uuid4())

        st.query_params["thread_id"] = st.session_state.thread_id

        st.rerun()


# -------------------- MAIN CHAT INTERFACE --------------------

st.title("🤖 Document Q&A Assistant")

st.caption("Ask questions about your PDFs. Answers come with page-level sources.")

if not st.session_state.messages:
    st.info(
        "👋 Upload a PDF in the sidebar, then type or tap the 🎤 "
        "to ask your first question."
    )

# Display previous messages
for index, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Generate audio for assistant answers
        if message["role"] == "assistant":
            if message.get("audio"):
                st.audio(message["audio"], format="audio/wav")
            elif st.button(
                "🔊 Listen to Answer",
                key=f"tts_{index}"
            ):
                try:
                    with st.spinner("Generating audio..."):
                        message["audio"] = generate_speech(
                            text=message["content"],
                            language_code=tts_language
                        )
                    st.rerun()

                except requests.RequestException as error:
                    st.error(f"Could not generate audio: {error}")

        if message.get("sources"):
            with st.expander("View Sources"):
                for source in message["sources"]:
                    st.write(
                        f"📄 {source['filename']} — Page {source['page']}"
                    )


# -------------------- CHAT INPUT --------------------

prompt = st.chat_input("Ask about your uploaded documents...")


# -------------------- LIVE MIC (Sarvam streaming) --------------------

LIVE_MIC_HTML = """
<script>
function sarvamMic(LANG, WS_URL) {
  window.__sarvamLang = LANG;               // updated on every rerun
  if (window.__sarvamMicInstalled) { return; }
  window.__sarvamMicInstalled = true;

  let ws = null, ctx = null, stream = null, proc = null, src = null;
  let listening = false;

  const getTA = () =>
    document.querySelector('textarea[data-testid="stChatInputTextArea"]');

  function setValue(ta, value) {
    const setter = Object.getOwnPropertyDescriptor(
      HTMLTextAreaElement.prototype, "value").set;
    setter.call(ta, value);
    ta.dispatchEvent(new Event("input", { bubbles: true }));
  }

  function paint() {
    const btn = document.getElementById("sarvam-mic-btn");
    if (!btn) return;
    btn.textContent = listening ? "⏹" : "🎤";
    btn.style.background = listening ? "#ff4b4b" : "transparent";
  }

  function stop() {
    listening = false;
    try { if (proc) { proc.disconnect(); proc.onaudioprocess = null; } } catch (e) {}
    try { if (src) src.disconnect(); } catch (e) {}
    try { if (ctx) ctx.close(); } catch (e) {}
    try { if (stream) stream.getTracks().forEach((t) => t.stop()); } catch (e) {}
    try { if (ws) { ws.onclose = null; ws.close(); } } catch (e) {}
    ws = ctx = stream = proc = src = null;
    paint();
  }

  async function start() {
    const ta = getTA();
    if (!ta) return;

    const base = ta.value ? ta.value.trim() + " " : "";
    let finalText = "", interim = "";

    function render() {
      const el = getTA();
      if (!el) return;
      const spoken = (finalText + " " + interim).trim();
      setValue(el, base + spoken);
    }

    ctx = new AudioContext({ sampleRate: 16000 });
    await ctx.resume();

    try {
      stream = await navigator.mediaDevices.getUserMedia({
        audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true }
      });
    } catch (e) {
      stop();
      alert("Microphone access is blocked. Allow it in the browser address bar.");
      return;
    }

    ws = new WebSocket(WS_URL + "?language_code=" +
                       encodeURIComponent(window.__sarvamLang));
    ws.binaryType = "arraybuffer";

    ws.onmessage = (e) => {
      let m;
      try { m = JSON.parse(e.data); } catch (err) { return; }
      console.log("[sarvam]", m);

      const ev = String(m.event || m.type || "");
      const t = (m.transcript ?? m.text ??
                 (m.data && (m.data.transcript ?? m.data.text)) ?? "");

      if (ev.includes("error")) {
        alert("Speech error: " + (m.message || JSON.stringify(m)));
        stop();
      } else if (ev.includes("partial")) {
        interim = t;
        render();
      } else if (ev.includes("final")) {
        if (t) { finalText = (finalText + " " + t).trim(); }
        interim = "";
        render();
      }
    };

    ws.onerror = () => { stop(); };
    ws.onclose = (e) => { console.log("[sarvam] closed", e.code, e.reason); stop(); };

    ws.onopen = () => {
      console.log("[sarvam] ws open, audio state:", ctx.state, "rate:", ctx.sampleRate);
      src = ctx.createMediaStreamSource(stream);
      proc = ctx.createScriptProcessor(2048, 1, 1);

      proc.onaudioprocess = (ev) => {
        if (!ws || ws.readyState !== 1) return;
        const f = ev.inputBuffer.getChannelData(0);
        const pcm = new Int16Array(f.length);
        for (let i = 0; i < f.length; i++) {
          const s = Math.max(-1, Math.min(1, f[i]));
          pcm[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
        }
        ws.send(pcm.buffer);
        window.__sent = (window.__sent || 0) + 1;
        if (window.__sent === 1 || window.__sent % 50 === 0) {
          console.log("[sarvam] audio chunks sent:", window.__sent);
        }
      };

      src.connect(proc);
      proc.connect(ctx.destination);
      listening = true;
      paint();
    };
  }

  function toggle() { if (listening) { stop(); } else { start(); } }

  function ensureButton() {
    const ta = getTA();
    if (!ta || document.getElementById("sarvam-mic-btn")) return;
    const box = ta.closest('[data-testid="stChatInput"]');
    if (!box) return;

    box.style.position = "relative";
    ta.style.paddingRight = "40px";

    const btn = document.createElement("button");
    btn.id = "sarvam-mic-btn";
    btn.type = "button";
    btn.title = "Speak";
    btn.style.cssText =
      "position:absolute;right:52px;top:50%;transform:translateY(-50%);" +
      "width:34px;height:34px;border-radius:50%;border:none;" +
      "cursor:pointer;font-size:16px;z-index:10;";
    btn.addEventListener("click", toggle);
    box.appendChild(btn);
    paint();
  }

  // Stop streaming when the question is sent
  document.addEventListener("keydown", (e) => {
    if (listening && e.key === "Enter" && !e.shiftKey) { stop(); }
  }, true);
  document.addEventListener("click", (e) => {
    if (listening && e.target.closest('[data-testid="stChatInputSubmitButton"]')) {
      stop();
    }
  }, true);

  new MutationObserver(ensureButton).observe(document.body,
    { childList: true, subtree: true });
  ensureButton();
}

const pdoc = window.parent.document;
const old = pdoc.getElementById("sarvam-mic-script");
if (old) { old.remove(); }
const s = pdoc.createElement("script");
s.id = "sarvam-mic-script";
s.textContent = "(" + sarvamMic.toString() + ")(" +
  JSON.stringify("__LANG__") + "," + JSON.stringify("__WS__") + ");";
pdoc.head.appendChild(s);
</script>
"""

components.html(
    LIVE_MIC_HTML
    .replace("__LANG__", tts_language)
    .replace("__WS__", STT_WS_URL),
    height=0
)


# -------------------- QUESTION PROCESSING --------------------

if prompt:
    text = prompt.strip()

    if not documents:
        st.warning("Please upload at least one PDF document first.")

    elif text:
        st.session_state.messages.append({"role": "user", "content": text})

        with st.chat_message("user"):
            st.markdown(text)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    result = ask_question(text)
                except requests.RequestException as error:
                    st.error(f"Could not generate answer: {error}")
                else:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result["answer"],
                        "sources": result.get("sources", [])
                    })
                    st.rerun()