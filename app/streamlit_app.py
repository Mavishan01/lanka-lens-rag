"""
Streamlit front-end for the Multimodal RAG system.
Run with: streamlit run app/streamlit_app.py
"""

import sys
import os

# Add project root to Python path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st
from retrieval.query_classifier import classify_query
from retrieval.structured_retriever import structured_retrieve, extract_filters
from retrieval.semantic_retriever import semantic_retrieve
from retrieval.image_retriever import image_retrieve
from retrieval.attraction_retriever import retrieve_attractions_by_ids
from retrieval.hybrid_retriever import hybrid_retrieve
from retrieval.context_integrator import integrate_context
from llm.generation_chain import generate_response

st.set_page_config(page_title="Sri Lanka Tourism RAG", page_icon="🏝️")
st.title("🏝️ Sri Lanka Tourism Multimodal RAG")

query = st.text_input("Ask about a destination, wildlife, or experience:")
uploaded_image = st.file_uploader("Optional: upload a photo to find similar places", type=["jpg", "jpeg", "png"])

if st.button("Search") and (query or uploaded_image):
    image_path = None
    try: 
        if uploaded_image:
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_image.name)[1]) as tmp_file:
                tmp_file.write(uploaded_image.getbuffer())
                image_path = tmp_file.name

        # If no text query was given, use a sensible default
        # if not query and image_path:
        #     query = "Find attractions that look similar to this image"

        qtype = classify_query(query, image_path)
        st.caption(f"Detected query type: **{qtype}**")

        image_hits = None   # will hold Chroma results when available

        if qtype == "structured":
            print("\n========== QUERY TYPE: STRUCTURED ==========")
            print(f"qtype = {qtype}")

            rows = structured_retrieve(extract_filters(query))
            context = "\n".join(str(r) for r in rows)

        elif qtype == "semantic":
            print("\n========== QUERY TYPE: SEMANTIC ==========")
            print(f"qtype = {qtype}")

            hits = semantic_retrieve(query)
            context = "\n".join(doc.page_content for doc, _ in hits)

        elif qtype == "image":
            print("\n========== QUERY TYPE: IMAGE ==========")
            print(f"qtype = {qtype}")

            image_hits = image_retrieve(query_image_path=image_path, query_text=query)
    
            context_lines = []
            
            if image_hits and image_hits.get("metadatas"):

                attraction_ids = [
                    meta["attraction_id"]
                    for meta in image_hits["metadatas"][0]
                ]
                print(f"Retrieved attraction IDs: {attraction_ids}")

                attractions = retrieve_attractions_by_ids(attraction_ids)
                print("\nRetrieved attractions from database:")
                
                for attraction in attractions:
                    print(attraction)
                    context_lines.append(str(attraction))

            context = "\n".join(context_lines)
            

        else:  #hybrid
            print("\n========== QUERY TYPE: HYBRID ==========")
            print(f"qtype = {qtype}")
            
            results = hybrid_retrieve(query, extract_filters(query), image_path)
            print("\n----- Structured Results -----")
            print(results["structured"])

            print("\n----- Semantic Results -----")
            print(results["semantic"])

            print("\n----- Image Results -----")
            print(results["images"])

            image_hits = results.get("images")
            context = integrate_context(
                results["structured"], 
                results["semantic"], 
                image_hits
            )
        
        # ---------- Show retrieved images ----------
        if image_hits and image_hits.get("metadatas"):
            st.markdown("### Visually similar places")
            cols = st.columns(min(5, len(image_hits["metadatas"][0])))

            for i, meta in enumerate(image_hits["metadatas"][0]):
                img_path = meta.get("path") or meta.get("file_path")
                attraction_name = meta.get("name", meta.get("attraction_id", "Unknown"))

                if img_path and os.path.exists(img_path):
                    with cols[i % len(cols)]:
                        st.image(img_path, caption=attraction_name, width="stretch")
                else:
                    with cols[i % len(cols)]:
                        st.write(f"Image not found: {attraction_name}")

        print("\nJust before passing to the LLM")
        print(f"query : {query}")
        print(f"context : {context}")

        answer = generate_response(query, context)
        st.markdown("### Answer")
        st.write(answer)

        with st.expander("Retrieved context (debug view)"):
            st.text(context)
            
    finally:
        # Clean up the temporary image file
        if image_path and os.path.exists(image_path):
            os.remove(image_path)