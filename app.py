import streamlit as st
import os
from datetime import datetime
import db
import analytics
from prompt_templates import BASE_SYSTEM_PROMPT, GENERATION_INSTRUCTION
from ollama import chat
import pyperclip
import sys
from detect_system import get_system_info, select_model

# Initialize database
db.init_db()

# --- Model Selection and System Info ---
system_info = get_system_info()
selected_model = select_model(system_info)

# Allow overriding model via CLI argument --force-model
force_model = None
if "--force-model" in sys.argv:
    try:
        force_model_index = sys.argv.index("--force-model") + 1
        if force_model_index < len(sys.argv):
            force_model = sys.argv[force_model_index]
    except (ValueError, IndexError):
        st.warning("Usage: streamlit run app.py -- --force-model <model_name>")

MODEL = os.environ.get("POSTMIND_MODEL") or force_model or selected_model

st.sidebar.subheader("System Info & Model")
st.sidebar.write(f"Detected RAM: {system_info['ram_gb']}GB")
st.sidebar.write(f"CPU cores: {system_info['cpu_cores']}")
if system_info['gpu_names']:
    st.sidebar.write(f"GPU: {', '.join(system_info['gpu_names'])}")
else:
    st.sidebar.write("GPU: Not detected")
st.sidebar.write(f"Using model: **{MODEL}**")

if system_info['ram_gb'] < 8:
    st.sidebar.warning("Low RAM (<8GB). Consider upgrading or using a more lightweight model if performance is an issue.")
elif force_model and force_model != selected_model:
    st.sidebar.info(f"Model overridden by CLI: **{force_model}** (Auto-detected: {selected_model})")

def format_memory_block():
    top = db.get_top_by_rate(5)
    if not top:
        return "No memory yet."
    lines = []
    for r in top:
        lines.append(f"- ({r['likes_per_hour']:.2f} L/hr) {r['text'][:120]}")
    return "\n".join(lines)

def generate_candidates(user_input):
    memory_block = format_memory_block()
    system_prompt = BASE_SYSTEM_PROMPT.strip()
    user_msg = GENERATION_INSTRUCTION.format(user_input=user_input, memory_block=memory_block)
    messages = [
        {"role":"system", "content": system_prompt},
        {"role":"user", "content": user_msg}
    ]
    # console.print("[italic]Generating... (this will call your local Ollama model)[/italic]") # Replaced with st.info
    try:
        resp = chat(model=MODEL, messages=messages)
        text = resp.message.content
        return text
    except Exception as e:
        st.error(f"Error calling Ollama: {e}") # Replaced with st.error
        return ""

def parse_candidates(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    candidates = []
    current_candidate = []
    
    # Skip any leading text that doesn't start with a number (e.g., "Okay, here are 3 X post options...")
    started_candidates = False
    
    for line in lines:
        # Check if the line starts with a number followed by a dot or parenthesis
        is_numbered_candidate = line.startswith(tuple(f"{i}." for i in range(1, 10))) or \
                                line.startswith(tuple(f"{i})" for i in range(1, 10)))
        
        if is_numbered_candidate:
            started_candidates = True
            if current_candidate:
                candidates.append(" ".join(current_candidate).strip())
                current_candidate = []
            parts = line.split(' ', 1)
            if len(parts) > 1:
                current_candidate.append(parts[1])
            else:
                current_candidate.append(line) # In case there's no space after the number
        elif started_candidates:
            # If we've started parsing candidates, continue to append subsequent lines
            # as part of the current candidate, even if they aren't numbered.
            current_candidate.append(line)
        # If not a numbered candidate and we haven't started candidates yet, skip the line

    if current_candidate:
        candidates.append(" ".join(current_candidate).strip())
    
    return [c for c in candidates if c][:3]

st.set_page_config(layout="wide")
st.title("🧠 PostMind - AI Powered X Post Generator")

# --- Input Section ---
user_input = st.text_area("What's on your mind today?", "", height=100)

if st.button("Generate Post Ideas"): # This will trigger the generation
    if not user_input.strip():
        st.error("Input cannot be empty. Please type something.")
    elif len(user_input.strip().split()) < 3:
        st.error("Please enter at least 3 words to generate a meaningful post.")
    else:
        with st.spinner("Generating... (this will call your local Ollama model)"):
            raw = generate_candidates(user_input)
        
        if not raw:
            st.error("Failed to generate candidates from the model. Please check your Ollama server and model, or try again.")
        else:
            cands = parse_candidates(raw)
            if not cands:
                st.error("Model didn't return valid candidates — try again or switch model.")
            else:
                st.session_state['candidates'] = cands
                st.session_state['user_input'] = user_input # Store user input for regeneration

# --- Display Section for Generated Posts ---
st.subheader("Your Post Ideas")

if 'candidates' in st.session_state and st.session_state['candidates']:
    for i, cand in enumerate(st.session_state['candidates'], start=1):
        col1, col2 = st.columns([0.1, 0.9])
        with col1:
            st.write(f"**{i}.**")
        with col2:
            st.write(cand)
            if st.button(f"Save & Post {i}", key=f"save_post_{i}"):
                id_ = db.add_candidate(cand)
                db.mark_posted(id_, posted_at=datetime.utcnow().isoformat())
                st.success(f"Post {i} saved and marked as posted! Text copied to clipboard.")
                pyperclip.copy(cand)
                del st.session_state['candidates'] # Clear candidates after saving

    # Manual edit option
    with st.expander("Edit Manually"):
        manual_post = st.text_area("Type your post (max 240 chars)", max_chars=240, key="manual_edit_area")
        if st.button("Save Manual Post", key="save_manual"):
            if not manual_post.strip():
                st.error("Manual post cannot be empty.")
            elif len(manual_post) > 240:
                st.error("Post too long! Please keep it under 240 characters.")
            else:
                id_ = db.add_candidate(manual_post)
                db.mark_posted(id_, posted_at=datetime.utcnow().isoformat())
                st.success(f"Manual post saved and marked as posted! Text copied to clipboard.")
                pyperclip.copy(manual_post)
                del st.session_state['candidates'] # Clear candidates after saving

    if st.button("Regenerate Ideas", key="regen_button"):
        if 'user_input' in st.session_state and st.session_state['user_input']:
            with st.spinner("Regenerating... (this will call your local Ollama model)"):
                raw = generate_candidates(st.session_state['user_input'])
            if not raw:
                st.error("Failed to regenerate candidates.")
                del st.session_state['candidates']
            else:
                cands = parse_candidates(raw)
                if not cands:
                    st.error("Regeneration returned no valid candidates. Please try different input.")
                    del st.session_state['candidates']
                else:
                    st.session_state['candidates'] = cands

else:
    st.info("Type something in the box above and click 'Generate Post Ideas' to get started!")

# --- Recent Posts & Engagement ---
st.subheader("Recent Posts & Engagement")

recent_posts = db.get_recent_posts(5)
if recent_posts:
    st.write("Here are your most recent posts:")
    for post in recent_posts:
        st.markdown(f"- **ID:** {post['id']} | **Text:** {post['text'][:100]}... | **Posted:** {post['posted_at'] or 'No'}")
        if post['posted_at'] and (post['likes'] is None or post['likes'] == 0):
            st.warning(f"Post ID {post['id']} has no engagement recorded.")
            if st.button(f"Record Engagement for Post {post['id']}", key=f"record_engagement_{post['id']}"):
                st.session_state['current_engagement_post_id'] = post['id']

    if 'current_engagement_post_id' in st.session_state:
        post_to_engage = db.get_recent_posts(limit=1, post_id=st.session_state['current_engagement_post_id'])[0] # Assuming get_recent_posts can filter by ID
        if post_to_engage:
            st.markdown(f"--- \n [bold]Recording Engagement for Post:[/bold] {post_to_engage['text']}\n")
            
            with st.form(key=f"engagement_form_{post_to_engage['id']}"):
                likes = st.number_input("Likes received", min_value=0, value=post_to_engage['likes'] or 0, key=f"likes_{post_to_engage['id']}")
                engagement = st.number_input("Total engagement (likes + retweets + replies, etc.)", min_value=0, value=post_to_engage['engagement'] or likes, key=f"engagement_{post_to_engage['id']}")
                views = st.number_input("Views/Impressions", min_value=0, value=post_to_engage['views'] or 0, key=f"views_{post_to_engage['id']}")
                
                if st.form_submit_button("Save Engagement"):
                    db.update_engagement(post_to_engage['id'], likes=likes, engagement=engagement, views=views)
                    st.success(f"Engagement recorded for post id={post_to_engage['id']}!")
                    del st.session_state['current_engagement_post_id']

else:
    st.info("No recent posts yet. Generate some ideas and mark them as posted!")

# Extend get_recent_posts in db.py to allow filtering by ID
# In db.py, modify get_recent_posts to accept an optional post_id
