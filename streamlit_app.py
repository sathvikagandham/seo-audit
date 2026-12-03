import streamlit as st
from app.crawler import crawl_site, validate_url
from app.metrics import evaluate_metrics
from app.scoring import compute_overall_score
from app.llm_advisor import generate_action_plan

st.set_page_config(page_title="SEO Audit App", layout="wide")
st.title("🤖 AI Marketing Intelligence Assistant")
st.write("Enter a product website URL to crawl and audit its SEO.")

url = st.text_input("Website URL", "https://fastapi.tiangolo.com")

if st.button("Run Audit"):
    if not url:
        st.error("Please enter a URL.")
    else:
        try:
            validate_url(url)
            
            with st.spinner("Crawling website and computing metrics..."):
                crawl = crawl_site(url)
                metrics = evaluate_metrics(crawl)
                score = compute_overall_score(metrics)
                
                report_dict = {
                    "url": url,
                    "pages_crawled": crawl.pages_crawled,
                    "overall_score": score,
                    "metrics": [m.model_dump() for m in metrics],
                    "crawl_errors": crawl.crawl_errors
                }
                
                plan = generate_action_plan(report_dict)
                report_dict["action_plan"] = plan.model_dump()
                
                st.success(f"Audit Complete! Overall Score: {score}/100")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("📊 Metrics")
                    for m in metrics:
                        st.metric(label=m.name, value=f"{m.score}/100", delta="Pass" if m.passed else "Fail")
                        
                with col2:
                    st.subheader("📝 Action Plan")
                    for item in plan.items:
                        st.info(f"**{item.priority}** | {item.metric}\n\n**Action:** {item.action}\n\n**Impact:** {item.impact}")
                
                st.subheader("Raw JSON Output")
                st.json(report_dict)
                
        except ValueError as e:
            st.error(f"Invalid URL: {e}")
        except Exception as e:
            st.error(f"An error occurred: {e}")