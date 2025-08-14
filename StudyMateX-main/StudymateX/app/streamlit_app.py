import sys
import os

# Ensure the project root is in sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
import streamlit as st
import tempfile
from pathlib import Path
import os
import json
from dotenv import load_dotenv

from ingest.pdf_ingest import process_uploaded_files
from ingest.chunker import make_chunks
from embedding.embed_index import EmbeddingIndex
from retriever.retriever import Retriever
from llm.groq_client import GroqLLM

# NeuroFlow imports
import asyncio
from neuroadaptive.neuroflow_companion import NeuroFlowCompanion

load_dotenv()

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE_WORDS", 500))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP_WORDS", 100))
EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
BATCH_SIZE = int(os.getenv("EMBEDDING_BATCH", 32))
TOP_K = int(os.getenv("TOP_K", 3))

# Default system instructions (removed from UI and hardcoded)
DEFAULT_SYSTEM_INSTRUCTIONS = "You are a helpful, concise study assistant. Cite sources."

from utils.translation import translate

# Set page config as the first Streamlit command
st.set_page_config(page_title="StudyMateX", layout="wide")

# Language selection
language = st.sidebar.selectbox("Select Language", ["en", "hi", "ta", "kn"])
st.title(translate("title", language))

# Session state
if "index" not in st.session_state:
    st.session_state.index = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "quiz" not in st.session_state:
    st.session_state.quiz = None  # structure: {questions: [...], answers: [...], score: int}
if "quiz_state" not in st.session_state:
    st.session_state.quiz_state = {"current": 0, "selected": {}, "submitted": False}
if "neuroflow_session" not in st.session_state:
    st.session_state.neuroflow_session = None
if "neuroflow_insights" not in st.session_state:
    st.session_state.neuroflow_insights = None

# Sidebar controls for a polished, presentation-ready experience
with st.sidebar:
    st.subheader(translate("quiz_generator", language))
    with st.expander(translate("build_quiz", language)):
        num_q = st.number_input(translate("number_questions", language), 3, 25, 5)
        num_choices = st.selectbox(translate("choices_per_question", language), [3, 4, 5], index=1)
        gen_quiz = st.button(translate("generate_quiz", language), type="primary", disabled=st.session_state.index is None)
        if gen_quiz:
            if st.session_state.index is None:
                st.warning(translate("upload_process_pdfs", language))
            else:
                try:
                    # Sample top chunks to seed quiz topics
                    # We pick random chunks from the metadatas in the index
                    metas = getattr(st.session_state.index, "metadatas", [])
                    if not metas:
                        st.warning("No chunks available to generate a quiz.")
                    else:
                        sample_topics = []
                        step = max(1, len(metas) // max(10, num_q))
                        for i, m in enumerate(metas[::step][: num_q * 2]):
                            # Use the chunk text as a topic seed
                            sample_topics.append(m.get("text", ""))
                        # Ask LLM to produce a JSON quiz
                        llm = GroqLLM()
                        quiz_prompt = (
                            "You are a strict quiz generator. Create a multiple-choice quiz based ONLY on the provided context.\n"
                            "Rules:\n"
                            "- Every question must be answerable from the context.\n"
                            "- Keep questions concise, clear, and factual.\n"
                            "- Provide exactly one correct answer and other plausible distractors.\n"
                            "- Return ONLY valid JSON with this exact structure:\n"
                            "{\n"
                            '  "questions": [\n'
                            "    {\n"
                            '      "question": "string",\n'
                            '      "choices": ["string1", "string2", ...],\n'
                            '      "answer_index": 0\n'
                            "    }\n"
                            "  ]\n"
                            "}\n"
                            f"- Choices per question: exactly {num_choices} choices.\n"
                            f"- Number of questions: exactly {num_q}.\n"
                            "- Do not include any markdown formatting or explanations.\n"
                            "- Ensure answer_index is a valid integer (0 to {num_choices-1}).\n\n"
                            f"Context:\n{chr(10).join(sample_topics[:20])}\n"
                        )
                        raw = llm.generate(quiz_prompt, temperature=0.1, max_tokens=1200)
                            
                        # Clean and parse JSON
                        data = None
                        try:
                            # Remove markdown code blocks if present
                            raw_clean = raw.strip()
                            if raw_clean.startswith("```json"):
                                raw_clean = raw_clean[7:]
                            if raw_clean.startswith("```"):
                                raw_clean = raw_clean[3:]
                            if raw_clean.endswith("```"):
                                raw_clean = raw_clean[:-3]
                            
                            data = json.loads(raw_clean.strip())
                            
                            # Validate quiz structure
                            if not isinstance(data, dict) or "questions" not in data:
                                st.error("Invalid quiz format: missing 'questions' field")
                                raise ValueError("Invalid format")
                                
                            qs = data["questions"]
                            valid = []
                            
                            for q in qs:
                                if not isinstance(q, dict):
                                    continue
                                    
                                question = q.get("question", "").strip()
                                choices = q.get("choices", [])
                                ans_idx = q.get("answer_index")
                                
                                # Validate all required fields
                                if not question:
                                    continue
                                    
                                if not isinstance(choices, list) or len(choices) != num_choices:
                                    continue
                                    
                                if not all(isinstance(c, str) and c.strip() for c in choices):
                                    continue
                                    
                                if not isinstance(ans_idx, int) or ans_idx < 0 or ans_idx >= len(choices):
                                    continue
                                    
                                valid.append({
                                    "question": question,
                                    "choices": choices,
                                    "answer_index": ans_idx
                                })
                            
                            if not valid:
                                st.error("Quiz generation failed: no valid questions generated. Try reducing the number of questions or ensure your PDF has sufficient content.")
                            else:
                                st.session_state.quiz = {"questions": valid}
                                st.session_state.quiz_state = {"current": 0, "selected": {}, "submitted": False}
                                st.success(f"Generated {len(valid)} valid questions.")
                                
                        except json.JSONDecodeError as e:
                            st.error(f"Failed to parse quiz response: {str(e)[:100]}...")
                            st.write("Raw response:", raw[:200] + "..." if len(raw) > 200 else raw)
                        except ValueError as e:
                            st.error(str(e))
                except Exception as e:
                    st.error(f"Quiz generation error: {e}")

    cols = st.columns(2)
    with cols[0]:
        if st.button("Clear chat"):
            st.session_state.messages = []
            st.rerun()
    with cols[1]:
        chat_md = "\n\n".join([
            (f"**User:** {m['content']}" if m.get('role') == 'user' else f"**Assistant:** {m.get('content','')}")
            for m in st.session_state.messages
        ])
        st.download_button("Download chat", data=chat_md, file_name="studymate_chat.md", mime="text/markdown")

    st.subheader("")
    # Settings removed and set to default values
    # Define UI control variables with default values
    top_k_ui = TOP_K
    min_score_ui = 0.0  # No minimum score filtering by default
    temperature_ui = 0.1  # Low temperature for consistent answers

    # NeuroFlow Integration
    st.subheader("🧠 NeuroFlow Learning")
    with st.expander("Neuroadaptive Learning"):
        if st.button("Start NeuroFlow Session", type="secondary"):
            if st.session_state.index is None:
                st.warning("Please upload and process PDFs first.")
            else:
                try:
                    # Initialize NeuroFlow session
                    neuroflow = NeuroFlowCompanion()
                    session_info = asyncio.run(neuroflow.start_learning_session(
                        user_id="streamlit_user",
                        content_type="pdf_study"
                    ))
                    st.session_state.neuroflow_session = session_info
                    st.success("NeuroFlow session started! 🧠")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to start NeuroFlow session: {e}")
        
        if st.session_state.neuroflow_session:
            st.info("NeuroFlow session active")
            if st.button("Get Learning Insights"):
                try:
                    neuroflow = NeuroFlowCompanion()
                    insights = asyncio.run(neuroflow.get_learning_insights())
                    st.session_state.neuroflow_insights = insights
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to get insights: {e}")
        
        if st.session_state.neuroflow_insights:
            st.subheader("📊 Learning Insights")
            insights = st.session_state.neuroflow_insights
            if "message" in insights:
                st.write(insights["message"])
            else:
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Average Focus", f"{insights.get('average_focus', 0):.1f}%")
                    st.metric("Flow Sessions", insights.get('flow_sessions', 0))
                with col2:
                    st.metric("Stress Management", f"{insights.get('stress_management', 0):.1f}%")
                    st.metric("Optimal Duration", f"{insights.get('optimal_learning_time', {}).get('optimal_duration', 0)} min")
                
                if insights.get('personalized_recommendations'):
                    st.subheader("🎯 Recommendations")
                    for rec in insights['personalized_recommendations']:
                        st.write(f"• {rec}")

    # To-Do List Generator
    st.subheader("✅ To-Do List Generator")
    with st.expander("Generate Learning Tasks"):
        if st.button("Generate To-Do List", type="secondary"):
            if st.session_state.index is None:
                st.warning("Please upload and process PDFs first.")
            else:
                try:
                    # Get top chunks to generate learning tasks
                    retriever = Retriever(st.session_state.index)
                    hits = retriever.retrieve("learning objectives key concepts", top_k=10)
                    
                    if not hits:
                        st.warning("No content found to generate tasks.")
                    else:
                        # Extract key concepts
                        concepts = []
                        for hit in hits:
                            text = hit['meta']['text']
                            # Simple extraction of key phrases
                            words = text.split()
                            key_phrases = [' '.join(words[i:i+3]) for i in range(0, len(words), 3) if len(words[i:i+3]) == 3]
                            concepts.extend(key_phrases[:5])  # Take first 5 phrases from each chunk
                        
                        # Generate learning tasks
                        llm = GroqLLM()
                        todo_prompt = (
                            "Based on the following content from a study PDF, generate a concise to-do list of learning tasks. "
                            "Focus on actionable items that a student should complete to master the material.\n\n"
                            f"Content snippets: {' '.join(concepts[:50])}\n\n"
                            "Generate a numbered list of 5-8 specific learning tasks. Format as:\n"
                            "1. [Action verb] [specific topic/concept]\n"
                            "2. [Action verb] [specific topic/concept]\n"
                            "...\n"
                        )
                        
                        todo_list = llm.generate(todo_prompt, temperature=0.3, max_tokens=500)
                        
                        st.subheader("📋 Your Learning To-Do List")
                        st.markdown(todo_list)
                        
                        # Allow users to save the to-do list
                        st.download_button(
                            label="Download To-Do List",
                            data=todo_list,
                            file_name="learning_todo.md",
                            mime="text/markdown"
                        )
                        
                except Exception as e:
                    st.error(f"Failed to generate To-Do list: {e}")

uploaded_files = st.file_uploader("Upload PDF files", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    tmpdir = Path(tempfile.gettempdir()) / "studymate_uploads"
    tmpdir.mkdir(parents=True, exist_ok=True)
    paths = []
    for uf in uploaded_files:
        p = tmpdir / uf.name
        p.write_bytes(uf.getbuffer())
        paths.append(p)

    corpus = process_uploaded_files(paths)

    metadatas, texts = [], []
    for doc in corpus:
        chunks = make_chunks(doc["text"], chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
        for c in chunks:
            metadatas.append({"source": doc["path"], "chunk_id": c["chunk_id"], "text": c["text"]})
            texts.append(c["text"])

    emb_index = EmbeddingIndex(model_name=EMBED_MODEL, normalize=True)
    embeddings = emb_index.embed_texts(texts, batch_size=BATCH_SIZE)
    emb_index.build_index(embeddings, metadatas)
    st.session_state.index = emb_index
    st.success("✅ PDF processed and indexed.")

# Quiz display section
if st.session_state.quiz and st.session_state.quiz.get("questions"):
    st.header("📊 Quiz")
    questions = st.session_state.quiz["questions"]
    current = st.session_state.quiz_state["current"]
    selected = st.session_state.quiz_state["selected"]
    
    # Check if all questions have been answered
    if len(selected) == len(questions):
        # Show final results
        st.subheader("🎯 Quiz Results")
        
        correct_count = 0
        for i, question in enumerate(questions):
            user_answer = selected.get(i)
            correct_answer = question["answer_index"]
            
            st.write(f"**Question {i+1}:** {question['question']}")
            
            for j, choice in enumerate(question["choices"]):
                if j == correct_answer:
                    st.write(f"✅ **{choice}** (Correct)")
                elif j == user_answer and j != correct_answer:
                    st.write(f"❌ **{choice}** (Your answer - incorrect)")
                elif j == user_answer and j == correct_answer:
                    st.write(f"✅ **{choice}** (Your answer - correct)")
                else:
                    st.write(f"   {choice}")
            
            if user_answer == correct_answer:
                correct_count += 1
                st.success("Correct!")
            else:
                st.error(f"Incorrect. Correct answer: {question['choices'][correct_answer]}")
            st.write("---")
        
        score = (correct_count / len(questions)) * 100
        st.success(f"**Final Score: {correct_count}/{len(questions)} ({score:.1f}%)**")
        
        if st.button("Retake Quiz"):
            st.session_state.quiz = None
            st.session_state.quiz_state = {"current": 0, "selected": {}, "submitted": False}
            st.rerun()
    
    elif current < len(questions):
        question = questions[current]
        st.subheader(f"Question {current + 1} of {len(questions)}")
        st.write(question["question"])
        
        # Get current selection
        current_selection = selected.get(current)
        
        # Display choices as radio buttons with proper key management
        choice = st.radio(
            "Select your answer:",
            question["choices"],
            key=f"q_{current}",
            index=current_selection if current_selection is not None else None
        )
        
        # Save answer immediately when selected
        if choice is not None:
            selected[current] = question["choices"].index(choice)
            st.session_state.quiz_state["selected"] = selected
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Previous", disabled=current == 0):
                st.session_state.quiz_state["current"] = max(0, current - 1)
                st.rerun()
        
        with col2:
            if st.button("Next", disabled=current == len(questions) - 1):
                st.session_state.quiz_state["current"] = min(len(questions) - 1, current + 1)
                st.rerun()
        
        with col3:
            # Enable submit button when all questions are answered
            if st.button("Submit All Answers", disabled=len(selected) < len(questions)):
                st.session_state.quiz_state["submitted"] = True
                st.rerun()
        
        # Show progress
        progress = len(selected) / len(questions)
        st.progress(progress)
        st.write(f"Progress: {len(selected)}/{len(questions)} questions answered")
        
        # Show answer saved message
        if current in selected:
            st.success("Answer saved!")

# Display previous messages (old messages appear above new ones)
for msg in st.session_state.messages:
    role = msg.get("role", "assistant")
    content = msg.get("content", "")
    citations = msg.get("citations")
    avatar = "🧑‍🎓" if role == "user" else "🤖"
    with st.chat_message(role, avatar=avatar):
        st.markdown(content)
        # Show citations under assistant replies
        if role == "assistant" and citations:
            with st.expander("Sources"):
                for c in citations:
                    st.markdown(f"- {c}")

# Store greetings in a variable for easy updates
GREETINGS = [
    "hi", "hello", "hey", "good morning", "good afternoon", "good evening",
    "good day", "greetings", "howdy", "yo", "what's up", "sup", "hiya",
    "hi there", "hello there", "hey there", "morning", "afternoon", "evening"
]

# Chat input at the bottom
question = st.chat_input("Ask a question")
if question:
    # Check if it's a greeting (case-insensitive)
    is_greeting = any(greeting in question.lower() for greeting in GREETINGS)
    
    if is_greeting:
        # Handle greeting - check if document is uploaded
        if st.session_state.index is None:
            greeting_response = "Please upload a document before asking queries."
        else:
            greeting_response = "Hello! How may I assist today? Please ask the relevant queries related to the document."
        
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(greeting_response)
        st.session_state.messages.append({"role": "assistant", "content": greeting_response})
    else:
        # Normal processing
        if st.session_state.index is None:
            st.warning("Please upload and process PDFs first.")
        else:
            # Add user message
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("assistant", avatar="🤖"):
                with st.spinner("Thinking..."):
                    retriever = Retriever(st.session_state.index)
                    hits = retriever.retrieve(question, top_k=top_k_ui)

                # Filter by min score if desired
                filtered = [h for h in hits if h["score"] >= min_score_ui]
                if not filtered and hits:
                    filtered = [hits[0]]  # always keep best one as fallback

                context = "\n\n".join([
                    f"Source: {h['meta']['source']} (chunk {h['meta']['chunk_id']})\n{h['meta']['text']}"
                    for h in filtered
                ])
                if not context:
                    answer = "I couldn't find relevant content in the uploaded PDFs to answer that confidently."
                    citations = None
                else:
                    prompt = (
                        f"System: {DEFAULT_SYSTEM_INSTRUCTIONS}\n\n"
                        "Answer the question using only the following context. If the answer isn't in the context, say you don't know.\n\n"
                        f"Context:\n{context}\n\nQuestion: {question}"
                    )
                    try:
                        llm = GroqLLM()
                        answer = llm.generate(prompt, temperature=temperature_ui)
                    except Exception as e:
                        answer = f"Error generating answer: {e}"
                        citations = None
                    # Build citations list
                    citations = [
                        f"{h['meta']['source']} • chunk {h['meta']['chunk_id']}"
                        for h in filtered
                    ]
            st.markdown(answer)
            # Save assistant reply with citations
            st.session_state.messages.append({"role": "assistant", "content": answer, "citations": citations})
