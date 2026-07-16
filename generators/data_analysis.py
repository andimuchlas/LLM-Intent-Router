import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics: ML_MODELING, MLOPS, DATA_ENGINEERING, STATISTICS, VISUALIZATION, DATA_CLEANING, FEATURE_ENG
    subtopics = ["ML_MODELING", "MLOPS", "DATA_ENGINEERING", "STATISTICS", "VISUALIZATION", "DATA_CLEANING", "FEATURE_ENG"]
    
    datasets = [
        "Churn rate", "Sales prediction", "Anomaly detection", "Housing prices", "Sentiment analysis",
        "Fraud detection", "Customer segmentation", "Inventory demand forecasting", "Credit risk rating",
        "Medical diagnosis analysis", "Traffic flow statistics", "User conversion funnel"
    ]
    tools = ["Pandas", "Scikit-Learn", "TensorFlow", "Spark", "Airflow", "Matplotlib", "Seaborn", "PyTorch", "SQL", "BigQuery"]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 25000:
            attempts += 1
            ds = random.choice(datasets)
            tool = random.choice(tools)
            
            if sub == "ML_MODELING":
                tpl = random.choice([
                    f"how to train a Random Forest model for {ds}",
                    f"write code to train an XGBoost classification model on {ds}",
                    f"how to train a simple neural network using {tool} for {ds}",
                    f"write a training script for a linear regression model to predict {ds}"
                ])
            elif sub == "MLOPS":
                tpl = random.choice([
                    f"how to deploy the {ds} model using FastAPI and Docker",
                    f"set up {tool} to track experiment runs when training model {ds}",
                    f"how to monitor model drift in production for the {ds} model",
                    f"how to retrain the {ds} model periodically in production"
                ])
            elif sub == "DATA_ENGINEERING":
                tpl = random.choice([
                    f"build a simple ETL pipeline using {tool} for the {ds} data",
                    f"how to set up an Apache Airflow DAG to fetch {ds} data",
                    f"design an optimized data warehouse schema for {ds} analytics",
                    f"create a real-time data ingestion script using Kafka for {ds}"
                ])
            elif sub == "STATISTICS":
                tpl = random.choice([
                    f"perform a hypothesis t-test or ANOVA on the {ds} dataset",
                    f"calculate Spearman and Pearson correlations between variables in {ds}",
                    f"how to calculate the p-value from {ds} A/B testing data",
                    f"write a statistical formula to calculate the standard deviation of {ds} data"
                ])
            elif sub == "VISUALIZATION":
                tpl = random.choice([
                    f"create a bar chart or line plot for the sales trends of {ds}",
                    f"how to create a correlation heatmap using Seaborn for {ds}",
                    f"write {tool} code to plot a histogram of the {ds} data distribution",
                    f"build an interactive visualization dashboard to analyze {ds}"
                ])
            elif sub == "DATA_CLEANING":
                tpl = random.choice([
                    f"how to handle missing values using {tool} in {ds}",
                    f"write code to drop duplicate rows and remove outliers on {ds}",
                    f"how to detect and remove missing values on the {ds} dataset",
                    f"write a data cleaning script for cargo activity logs for {ds}"
                ])
            elif sub == "FEATURE_ENG":
                tpl = random.choice([
                    f"perform target encoding on categorical features for the {ds} dataset",
                    f"how to select the best features using SelectKBest",
                    f"write code to apply log transformation to normalize the data distribution of {ds}",
                    f"create a feature engineering script to extract date features in {ds}"
                ])
                
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "DATA",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
