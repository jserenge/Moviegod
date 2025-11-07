import streamlit as st
import pandas as pd
from src.recommender import MovieGod
import time

# Page configuration
st.set_page_config(
    page_title="Moviegod - Film Recommendations",
    page_icon=":clapper:",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #FFD700;
        font-size: 3rem;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    .movie-card {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        background-color: #f9f9f9;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .movie-title {
        color: #1f4e79;
        font-weight: bold;
        font-size: 1.3rem;
        margin-bottom: 5px;
    }
    .movie-year {
        color: #666;
        font-style: italic;
        margin-bottom: 10px;
    }
    .movie-description {
        color: #333;
        line-height: 1.5;
    }
    .moviegod-response {
        background-color: #1f4e79;
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin: 20px 0;
    }
    .sidebar-info {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize MovieGod
@st.cache_resource
def get_movie_god():
    return MovieGod()

# Initialize session state
if 'movie_god' not in st.session_state:
    st.session_state.movie_god = get_movie_god()
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
if 'show_greeting' not in st.session_state:
    st.session_state.show_greeting = True

movie_god = st.session_state.movie_god

# Sidebar
with st.sidebar:
    st.header("MovieGod Controls")
    
    # Settings
    st.subheader("Settings")
    num_recommendations = st.slider("Number of Recommendations", 1, 10, 5)
    
    # Quick filters
    st.subheader("Quick Queries")
    quick_queries = [
        "90s action movies",
        "feel-good comedies",
        "mind-bending sci-fi",
        "romantic comedies",
        "underrated gems",
        "classic horror",
        "animated movies",
        "foreign films"
    ]
    
    selected_quick = st.selectbox("Choose a quick query:", [""] + quick_queries)
    
    # Conversation history
    st.subheader("Conversation History")
    if st.session_state.conversation_history:
        for i, entry in enumerate(st.session_state.conversation_history[-5:], 1):
            st.markdown(f"{i}. {entry['query'][:30]}...")
    
    # Clear history
    if st.button("Clear History"):
        st.session_state.conversation_history = []
        st.session_state.show_greeting = True
        st.rerun()
    
    # Info
    st.markdown("---")
    st.markdown("""
    <div class="sidebar-info">
    <h4>How to Speak to MovieGod:</h4>
    <ul>
        <li><strong>Genres:</strong> "90s horror with practical effects"</li>
        <li><strong>Vibes:</strong> "feel-good with strong female leads"</li>
        <li><strong>References:</strong> "something like Parasite but funnier"</li>
        <li><strong>Specific:</strong> "Wes Anderson movies"</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

# Main content
st.markdown('<h1 class="main-header">MovieGod</h1>', unsafe_allow_html=True)

# Greeting
if st.session_state.show_greeting:
    greeting = movie_god.greet()
    st.markdown(f'<div class="moviegod-response">{greeting}</div>', unsafe_allow_html=True)

# Main query input
col1, col2 = st.columns([4, 1])

with col1:
    query = st.text_input(
        "What are your cinematic desires?",
        value=selected_quick if selected_quick else "",
        placeholder="e.g., 'mind-bending sci-fi', 'movies like The Office', 'feel-good 80s movies'",
        key="main_query"
    )

with col2:
    search_button = st.button("Get Recommendations", type="primary")

# Process query
if search_button or (query and query != ""):
    if query:
        st.session_state.show_greeting = False
        
        with st.spinner("MovieGod is searching the archives..."):
            # Parse subjective queries
            enhanced_query = movie_god.parse_subjective_query(query)
            
            # Get recommendations
            result = movie_god.generate_recommendations(enhanced_query, num_recommendations)
            
            # Add to conversation history
            st.session_state.conversation_history.append({
                'query': query,
                'result': result,
                'timestamp': time.time()
            })
        
        # Display MovieGod's response
        if result['moviegod_response']:
            st.markdown(f'<div class="moviegod-response">{result["moviegod_response"]}</div>', 
                       unsafe_allow_html=True)
        
        # Display recommendations
        if result['recommendations']:
            st.subheader("Recommendations")
            
            # Create tabs for different views
            tab1, tab2 = st.tabs(["Movie Cards", "Quick List"])
            
            with tab1:
                for i, rec in enumerate(result['recommendations'], 1):
                    st.markdown(f"""
                    <div class="movie-card">
                        <div class="movie-title">{i}. {rec['title']}</div>
                        <div class="movie-year">({rec['year']})</div>
                        <div class="movie-description">
                            <strong>Genre:</strong> {rec['genre']}<br>
                            <strong>Description:</strong> {rec['description']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
            with tab2:
                df = pd.DataFrame(result['recommendations'])
                st.dataframe(
                    df[['title', 'year', 'genre']],
                    use_container_width=True,
                    hide_index=True
                )
            
            # Refinement options
            st.subheader("Refine Your Choices")
            
            col1, col2 = st.columns(2)
            
            with col1:
                selected_movie = st.selectbox(
                    "Which movie intrigues you most?",
                    [""] + [f"{rec['title']} ({rec['year']})" for rec in result['recommendations']]
                )
            
            with col2:
                if selected_movie and st.button("More Like This"):
                    with st.spinner("MovieGod is finding similar content..."):
                        refined_result = movie_god.refine_recommendations(
                            query, selected_movie.split(" (")[0], num_recommendations
                        )
                        
                        if refined_result['recommendations']:
                            st.markdown(f'<div class="moviegod-response">{refined_result["moviegod_response"]}</div>', 
                                       unsafe_allow_html=True)
                            
                            st.subheader("Refined Recommendations")
                            for i, rec in enumerate(refined_result['recommendations'], 1):
                                st.markdown(f"""
                                <div class="movie-card">
                                    <div class="movie-title">{i}. {rec['title']}</div>
                                    <div class="movie-year">({rec['year']})</div>
                                    <div class="movie-description">
                                        <strong>Genre:</strong> {rec['genre']}<br>
                                        <strong>Description:</strong> {rec['description']}
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
        
        else:
            st.error("MovieGod knows not this one. Try a broader query (e.g., 'any year', broader genre) and try again!")
    
    else:
        st.warning("Enter a query to get recommendations.")

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("MovieGod Farewell"):
        farewell = movie_god.sign_off()
        st.markdown(f'<div class="moviegod-response">{farewell}</div>', unsafe_allow_html=True)

with col2:
    st.markdown("**Powered by:**")
    st.markdown("- Ollama (DeepSeek-R1)")
    st.markdown("- ChromaDB")
    st.markdown("- MovieGod Wisdom")

with col3:
    st.markdown("**Current Database:**")
    st.markdown("- 50 Essential Comedy Movies")
    st.markdown("- From Rotten Tomatoes")

# Add spacing
st.markdown("<br><br>", unsafe_allow_html=True)