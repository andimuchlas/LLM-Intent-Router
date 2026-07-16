import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    # Subtopics to generate: FE, BE, DATABASE, DEVOPS, ARCH, SECURITY, MOBILE, EMBEDDED, GAME_DEV, TEST, SCRIPTS, REVIEW
    subtopics = ["FE", "BE", "DATABASE", "DEVOPS", "ARCH", "SECURITY", "MOBILE", "EMBEDDED", "GAME_DEV", "TEST", "SCRIPTS", "REVIEW"]
    
    fe_frameworks = ["React", "Vue", "Angular", "Svelte", "Next.js", "Tailwind CSS", "Bootstrap", "Vite", "HTML/CSS"]
    fe_tasks = ["create responsive navbar", "implement dark mode toggle", "build state management with Redux", "fetch API data in component", "style landing page with grid", "validate login form inputs", "handle virtual scroll list"]
    
    be_techs = ["Node.js", "Go", "Python FastAPI", "Spring Boot", "Express", "Django", "ASP.NET Core", "Ruby on Rails"]
    be_tasks = ["create REST API endpoint", "implement JWT authentication middleware", "handle file upload multipart", "process background tasks queue", "integrate Stripe payment gateway", "write WebSocket broadcast handler"]
    
    db_techs = ["PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch", "SQLite", "Cassandra", "DynamoDB"]
    db_tasks = ["write optimized SQL join query", "design database schema for e-commerce", "create index to speed up lookup", "write database migration script", "set up Redis session caching", "configure replica set cluster"]
    
    devops_tools = ["Docker", "Kubernetes", "GitHub Actions", "Terraform", "Nginx", "Jenkins", "AWS EC2", "Docker Compose"]
    devops_tasks = ["write multi-stage Dockerfile", "configure Kubernetes deployment YAML", "set up CI/CD pipeline", "configure Nginx reverse proxy load balancer", "deploy microservice to AWS", "provision infrastructure using Terraform"]
    
    arch_patterns = ["Microservices", "Clean Architecture", "Hexagonal Architecture", "Domain Driven Design (DDD)", "MVC", "Event-Driven Architecture"]
    arch_tasks = ["design system architecture for payment gateway", "refactor spaghetti code to Clean Architecture", "apply Singleton design pattern", "implement Repository pattern helper", "draw class diagram for library system", "structure microservices communication"]
    
    sec_topics = ["SQL Injection", "XSS attack", "CSRF protection", "OAuth2 authorization", "AES encryption", "HTTPS SSL/TLS certificates", "Password hashing Bcrypt", "CORS policy configuration"]
    sec_tasks = ["audit code security vulnerabilities", "prevent SQL injection in raw queries", "implement AES-256-GCM encryption", "configure OAuth2 login flow", "sanitize input parameters to prevent XSS", "configure strict CORS policy header"]
    
    mob_frameworks = ["Flutter", "React Native", "SwiftUI", "Jetpack Compose", "Kotlin", "iOS Swift", "Android SDK"]
    mob_tasks = ["build native camera capture page", "handle push notifications receiver", "implement local storage with SQLite", "create animated splash screen", "handle offline sync state", "create deep linking route handler"]
    
    emb_chips = ["Arduino Uno", "Raspberry Pi", "ESP32", "STM32", "ESP8266", "MicroPython", "C++ Firmware"]
    emb_tasks = ["read temperature sensor DHT11", "control servo motor rotation", "connect to local Wi-Fi network", "read analog input voltage pins", "optimize deep sleep power consumption", "write firmware using freeRTOS tasks"]
    
    game_engines = ["Unity", "Unreal Engine", "Godot", "Pygame", "C# Shader", "C++ Unreal", "WebGL"]
    game_tasks = ["implement smooth character movement", "handle collision detection events", "write custom vertex/fragment shader", "create procedural world generation", "build inventory UI system", "manage game loop state machine"]
    
    test_frameworks = ["Jest", "Pytest", "Go Testing", "JUnit", "Mocha", "Selenium", "Cypress", "Mocking"]
    test_tasks = ["write unit test for utility helper", "mock HTTP API client response", "write integration test for user login flow", "assert error conditions in test case", "configure test coverage threshold report", "run end-to-end browser automation test"]

    scripts_tasks = ["backup database folder to zip", "scrape e-commerce product price list", "parse csv file and insert to mysql", "rename batch files in directory"]
    review_tasks = ["audit clean code style compliance", "check for memory leak or complexity issues", "review pull request for code formatting", "suggest optimization for spaghetti code"]

    for sub in subtopics:
        print(f"  -> Generating subtopic: {sub}...")
        sub_samples = []
        seen = set()
        attempts = 0
        while len(sub_samples) < target_count and attempts < 10000:
            attempts += 1
            if sub == "FE":
                fw = random.choice(fe_frameworks)
                t = random.choice(fe_tasks)
                tpl = random.choice([
                    f"how to {t} using {fw}",
                    f"create frontend code for {t} in {fw}",
                    f"write UI component for {t} using {fw}"
                ])
            elif sub == "BE":
                tech = random.choice(be_techs)
                t = random.choice(be_tasks)
                tpl = random.choice([
                    f"create backend script for {t} using {tech}",
                    f"write API handler for {t} in {tech}"
                ])
            elif sub == "DATABASE":
                tech = random.choice(db_techs)
                t = random.choice(db_tasks)
                tpl = random.choice([
                    f"write SQL query or code for {t} in {tech}",
                    f"how to perform {t} on {tech}"
                ])
            elif sub == "DEVOPS":
                tool = random.choice(devops_tools)
                t = random.choice(devops_tasks)
                tpl = random.choice([
                    f"create {tool} configuration for {t}",
                    f"how to deploy {t} using {tool}"
                ])
            elif sub == "ARCH":
                pat = random.choice(arch_patterns)
                t = random.choice(arch_tasks)
                tpl = random.choice([
                    f"how to design {t} with {pat} concept",
                    f"refactor this code to follow {pat} for {t}"
                ])
            elif sub == "SECURITY":
                topic = random.choice(sec_topics)
                t = random.choice(sec_tasks)
                tpl = random.choice([
                    f"how to secure the app from {topic} with {t}",
                    f"audit security vulnerabilities of {topic} on this code"
                ])
            elif sub == "MOBILE":
                fw = random.choice(mob_frameworks)
                t = random.choice(mob_tasks)
                tpl = random.choice([
                    f"create mobile app screen for {t} using {fw}",
                    f"write native module for {t} on {fw} platform"
                ])
            elif sub == "EMBEDDED":
                chip = random.choice(emb_chips)
                t = random.choice(emb_tasks)
                tpl = random.choice([
                    f"write firmware code for {chip} to {t}",
                    f"how to connect {chip} to {t}"
                ])
            elif sub == "GAME_DEV":
                eng = random.choice(game_engines)
                t = random.choice(game_tasks)
                tpl = random.choice([
                    f"write game engine script in {eng} for {t}",
                    f"how to implement character movement mechanic {t} in {eng}"
                ])
            elif sub == "TEST":
                fw = random.choice(test_frameworks)
                t = random.choice(test_tasks)
                tpl = random.choice([
                    f"create unit test or integration test for {t} using {fw}",
                    f"write test cases for {t} with {fw}"
                ])
            elif sub == "SCRIPTS":
                t = random.choice(scripts_tasks)
                tpl = random.choice([
                    f"create automation script to {t}",
                    f"write Python script to {t}",
                    f"help create a shell/bash script to {t}"
                ])
            elif sub == "REVIEW":
                t = random.choice(review_tasks)
                tpl = random.choice([
                    f"perform code review for {t}",
                    f"audit the following program code regarding {t}",
                    f"is this line of code implementation compliant with {t}"
                ])
            
            if tpl not in seen:
                seen.add(tpl)
                sub_samples.append({
                    "prompt": apply_style(tpl),
                    "task": "CODING",
                    "sub_task": sub,
                    "tool": TOOL_BY_SUBTASK[sub],
                    "difficulty": random.choice(["EASY", "MEDIUM", "HARD"]),
                    "execution": EXECUTION_BY_SUBTASK[sub]
                })
        print(f"    Completed subtopic: {sub} (generated {len(sub_samples)} samples in {attempts} attempts)")
        samples.extend(sub_samples)
        
    return samples
