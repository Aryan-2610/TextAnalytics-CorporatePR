import streamlit as st
import pandas as pd
from modules.data_ingestion import fetch_company_news
from modules.nlp_engine import get_entity_sentiment, analyze_press_release

st.set_page_config(page_title="Corporate PR Hub", layout="wide")

st.title("Corporate PR & Brand Intelligence System")
st.markdown("Automated Media Auditing & Audience Accessibility Platform.")

tab1, tab2 = st.tabs(["🌐 Media Sentiment Monitoring", "📝 Press Release Auditor"])

# --- TAB 1: Media Sentiment Monitoring ---
with tab1:
    st.header("Real-Time External Brand Tracking")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        target_brand = st.text_input("Specify target brand for entity isolation:", "Microsoft")
    with col2:
        st.write("")
        st.write("")
        fetch_btn = st.button("Execute Stream Analysis")
        
    if fetch_btn and target_brand:
        # Notice we are now asking the user to wait a bit longer since we are pulling 100 articles
        with st.spinner(f"Ingesting and analyzing up to 100 recent articles for '{target_brand}'..."):
            
            # Fetch the data (limit defaults to 100 now)
            news_items = fetch_company_news(target_brand)
            
            if news_items:
                processed_records = []
                for item in news_items:
                    score = get_entity_sentiment(item['content'], target_brand)
                    
                    if score > 0.05:
                        status = "Positive 🟢"
                    elif score < -0.05:
                        status = "Negative 🔴"
                    else:
                        status = "Neutral ⚪"
                        
                    processed_records.append({
                        "Raw Date": item['published_date'], # Keep the full raw date for Pandas to parse
                        "Media Headline": item['title'],
                        "Polarity Score": score,
                        "Classification": status
                    })
                
                # Convert our list of dictionaries into a Pandas DataFrame
                df = pd.DataFrame(processed_records)
                
                # ---------------------------------------------------------
                # NEW CODE: DATE PROCESSING & CHART GENERATION
                # ---------------------------------------------------------
                
                # 1. Convert the 'Raw Date' string into a real Date object
                df["Date"] = pd.to_datetime(df["Raw Date"]).dt.date
                
                # 2. Display the high-level average metric
                mean_polarity = df["Polarity Score"].mean()
                total_articles = len(df)
                
                col_metric1, col_metric2 = st.columns(2)
                col_metric1.metric(label="Aggregate Brand Sentiment Momentum", value=f"{mean_polarity:.2f}")
                col_metric2.metric(label="Total Articles Analyzed", value=total_articles)
                
                st.divider() # Adds a nice visual line
                
                # 3. Create the Time-Series Chart
                st.subheader("7-Day Brand Sentiment Trend")
                
                # Group the data by 'Date' and calculate the average Polarity Score for each day
                daily_sentiment = df.groupby("Date")["Polarity Score"].mean().reset_index()
                
                # Set the Date as the index so the chart knows to use it as the X-axis
                daily_sentiment.set_index("Date", inplace=True)
                
                # Draw the line chart
                st.line_chart(daily_sentiment)
                
                # ---------------------------------------------------------
                
                st.divider()
                st.subheader("Raw Article Data")
                
                # Drop the messy 'Raw Date' column before showing the table to the user
                display_df = df[["Date", "Media Headline", "Classification", "Polarity Score"]]
                st.dataframe(display_df, use_container_width=True)
                
            else:
                st.warning("Data stream yielded empty results for specified query.")

# --- TAB 2: Press Release Auditor ---
# (This section remains exactly the same as the previous code)
with tab2:
    st.header("Linguistic Audit Desk for Corporate Comms")
    st.markdown("Ensure draft text matches clear audience readability targets before publication.")
    
    input_draft = st.text_area("Paste corporate announcement draft below:", height=250)
    
    if st.button("Run Audit Pipeline") and input_draft:
        with st.spinner("Analyzing text layout configurations..."):
            audit = analyze_press_release(input_draft)
            
            readability_data = audit['readability']
            tone_data = audit['sentiment']
            
            m1, m2, m3 = st.columns(3)
            with m1:
                st.metric("Flesch-Kincaid Grade Level", f"{readability_data['flesch_kincaid']}")
                if readability_data['flesch_kincaid'] > 10.0:
                    st.error("Complexity exceeds general public guidelines.")
                else:
                    st.success("Target reading level matched.")
            with m2:
                st.metric("Gunning Fog Index", f"{readability_data['fog_index']}")
            with m3:
                st.metric("Complex Words Count", readability_data['complex_words'])
                
            st.info(f"**Structural Counts:** Sentences: {readability_data['total_sentences']} | Total Words: {readability_data['total_words']} | Est. Reading Duration: {readability_data['estimated_reading_time_sec']} seconds")
            
            st.subheader("Tone and Polarity Metrics Profile")
            st.write(f"**Positive Sentiment Value:** {tone_data['pos']*100:.1f}% | **Negative Sentiment Value:** {tone_data['neg']*100:.1f}% | **Neutral Distribution:** {tone_data['neu']*100:.1f}%")