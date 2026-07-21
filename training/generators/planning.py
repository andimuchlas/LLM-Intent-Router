import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics: STRATEGY, FINANCE, MARKETING, SALES, HR, PRODUCT_MGMT, OPERATIONS, CUSTOMER_SUPPORT, STARTUP
    subtopics = ["STRATEGY", "FINANCE", "MARKETING", "SALES", "HR", "PRODUCT_MGMT", "OPERATIONS", "CUSTOMER_SUPPORT", "STARTUP"]
    
    businesses = [
        "E-commerce startup", "B2B SaaS company", "Coffee shop chain", "Edtech platform",
        "Cargo logistics", "Ride sharing startup", "Fintech payment gateway", "Healthtech app",
        "Smart agriculture", "Cloud kitchen", "Digital marketing agency"
    ]
    tools = [
        "SWOT analysis", "Financial cashflow", "Sales funnel", "PESTEL analysis",
        "Porter's five forces", "Balanced Scorecard", "OKR framework"
    ]
    products = [
        "Mobile e-wallet app", "B2B accounting software", "Food delivery service",
        "Online coding course", "IoT smart home kit", "Herbal health supplement"
    ]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 25000:
            attempts += 1
            biz = random.choice(businesses)
            tool = random.choice(tools)
            prod = random.choice(products)
            
            if sub == "STRATEGY":
                tpl = random.choice([
                    f"create a {tool} for the business expansion of {biz}",
                    f"draft a long-term competitive strategy plan for {biz}",
                    f"how to apply the {tool} framework to increase the market share of {biz}"
                ])
            elif sub == "FINANCE":
                tpl = random.choice([
                    f"calculate financial cashflow projections and profit margins for {biz}",
                    f"how to optimize operational expenses and costs in {biz}",
                    f"analyze capital investment feasibility (CAPEX) for the development of {biz}"
                ])
            elif sub == "MARKETING":
                tpl = random.choice([
                    f"create a digital marketing campaign plan for the new product of {biz}",
                    f"how to increase the brand awareness of {biz} through social media",
                    f"design a go-to-market strategy for launching the product {prod} in {biz}"
                ])
            elif sub == "SALES":
                tpl = random.choice([
                    f"how to optimize conversion at each stage of the sales funnel for {biz}",
                    f"write a sales pitch script (cold email) for product {prod} from {biz}",
                    f"design a B2B sales strategy and sales pipeline for {biz}"
                ])
            elif sub == "HR":
                tpl = random.choice([
                    f"create an onboarding program structure design for new employees of {biz}",
                    f"how to draft performance evaluation KPIs for the internal team of {biz}",
                    f"design employee competency development (training) policies in {biz}"
                ])
            elif sub == "PRODUCT_MGMT":
                tpl = random.choice([
                    f"draft a product roadmap for launching new features for {biz}",
                    f"create a brief product requirement document (PRD) draft for {biz}",
                    f"design product success metrics for the release of {prod} in {biz}"
                ])
            elif sub == "OPERATIONS":
                tpl = random.choice([
                    f"how to streamline the supply chain for {biz}",
                    f"design an SOP for the customer order processing flow in {biz}",
                    f"create a daily operational efficiency audit plan for the {biz} office"
                ])
            elif sub == "CUSTOMER_SUPPORT":
                tpl = random.choice([
                    f"create a customer complaint email response template about slow shipping in {biz}",
                    f"write an FAQ guide for login issues in the {prod} app",
                    f"how to handle customer refund complaints on the {biz} platform"
                ])
            elif sub == "STARTUP":
                tpl = random.choice([
                    f"how to validate an MVP idea for the new product {prod}",
                    f"create a brief pitch deck for a {biz} startup fundraising campaign",
                    f"design a go-to-market strategy for launching the startup {biz}"
                ])
                
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "BUSINESS",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
