"""Transparent, deterministic resume-to-job matching (no external services)."""
import math
import re
from collections import Counter

# Canonical names and aliases; matches are bounded to avoid Java/JavaScript confusion.
SKILLS = {
    'Languages': {'Python': ['python'], 'Java': ['java'], 'JavaScript': ['javascript','js'], 'TypeScript': ['typescript','ts'], 'C++': ['c++','cpp'], 'C#': ['c#','c sharp'], 'Go': ['golang','go language'], 'Rust': ['rust'], 'PHP': ['php'], 'SQL': ['sql'], 'Kotlin': ['kotlin'], 'Swift': ['swift'], 'R': ['r programming','r language']},
    'Web & APIs': {'HTML': ['html','html5'], 'CSS': ['css','css3'], 'React': ['react','react.js','reactjs'], 'Angular': ['angular'], 'Vue': ['vue','vue.js','vuejs'], 'Node.js': ['node.js','nodejs','node js'], 'Express': ['express.js','expressjs','express'], 'Django': ['django'], 'Flask': ['flask'], 'FastAPI': ['fastapi'], 'Spring Boot': ['spring boot'], 'REST APIs': ['rest api','rest apis','restful','rest'], 'GraphQL': ['graphql'], 'Next.js': ['next.js','nextjs']},
    'Data & AI': {'Machine Learning': ['machine learning','ml'], 'Deep Learning': ['deep learning'], 'NLP': ['nlp','natural language processing'], 'Pandas': ['pandas'], 'NumPy': ['numpy'], 'scikit-learn': ['scikit-learn','sklearn'], 'TensorFlow': ['tensorflow'], 'PyTorch': ['pytorch'], 'Power BI': ['power bi','powerbi'], 'Tableau': ['tableau'], 'Excel': ['excel'], 'Data Visualization': ['data visualization','data visualisation'], 'Statistics': ['statistics','statistical analysis'], 'Computer Vision': ['computer vision'], 'LLMs': ['llm','llms','large language models'], 'OpenCV': ['opencv']},
    'Databases': {'SQLite': ['sqlite'], 'PostgreSQL': ['postgresql','postgres'], 'MySQL': ['mysql'], 'MongoDB': ['mongodb','mongo db'], 'Redis': ['redis'], 'Firebase': ['firebase'], 'Elasticsearch': ['elasticsearch']},
    'Cloud & DevOps': {'Git': ['git'], 'GitHub': ['github'], 'Docker': ['docker'], 'Kubernetes': ['kubernetes','k8s'], 'AWS': ['aws','amazon web services'], 'Azure': ['azure'], 'GCP': ['gcp','google cloud'], 'CI/CD': ['ci/cd','continuous integration','continuous delivery'], 'Linux': ['linux'], 'Terraform': ['terraform'], 'Jenkins': ['jenkins']},
    'Engineering': {'Data Structures': ['data structures','dsa'], 'Algorithms': ['algorithms','algorithm design'], 'OOP': ['oop','object oriented programming','object-oriented programming'], 'Unit Testing': ['unit testing','unit tests','pytest','junit'], 'Agile': ['agile','scrum'], 'System Design': ['system design'], 'Cybersecurity': ['cybersecurity','cyber security','information security'], 'Networking': ['networking','computer networks'], 'Accessibility': ['accessibility','wcag'], 'Microservices': ['microservices'], 'API Testing': ['api testing','postman']}
}
STOP = set('a an the and or in on of to for is are was were be been being with by as at from this that these those it its you your we our they their he she i me my will would can could should must have has had not but if so than then also about into using use used work working experience required preferred looking role candidate ability knowledge strong good skills skill years year'.split())
TOKEN = re.compile(r"[a-z0-9]+(?:[+#]+|[./-][a-z0-9]+)*", re.I)

def normalize(text):
    return ' '.join(text.casefold().split())

def extract_skills(text):
    text = normalize(text)
    found = {}
    for category, terms in SKILLS.items():
        for name, aliases in terms.items():
            if any(re.search(r'(?<![\w+#])' + re.escape(alias) + r'(?![\w+#])', text) for alias in aliases):
                found[name] = category
    return found

def tokens(text):
    return [t for t in TOKEN.findall(text.casefold()) if t not in STOP and len(t)>1]

def tfidf_similarity(a, b):
    counts = [Counter(tokens(a)), Counter(tokens(b))]
    vocab = counts[0].keys() | counts[1].keys()
    idf = {t: math.log(3 / (1 + sum(t in c for c in counts))) + 1 for t in vocab}
    vectors = [{t: (1+math.log(n))*idf[t] for t,n in c.items()} for c in counts]
    norms = [math.sqrt(sum(x*x for x in v.values())) for v in vectors]
    if not all(norms):
        return 0.0
    dot = sum(x * vectors[1].get(t, 0) for t,x in vectors[0].items())
    return min(1.0, max(0.0, dot/(norms[0]*norms[1])))

def analyze(resume, job):
    r, j = extract_skills(resume), extract_skills(job)
    matched = sorted(r.keys() & j.keys())
    missing = sorted(j.keys() - r.keys())
    extra = sorted(r.keys() - j.keys())
    coverage = len(matched)/len(j) if j else None
    similarity = tfidf_similarity(resume, job)
    score = .7*coverage + .3*similarity if coverage is not None else similarity
    categories = []
    for category in SKILLS:
        required = sorted(k for k,v in j.items() if v == category)
        if required:
            categories.append({'name':category, 'matched':sum(k in r for k in required), 'total':len(required)})
    tips = []
    if missing:
        tips.append('Prioritize these detected gaps: ' + ', '.join(missing[:5]) + '. Build small projects or courses to gain evidence before adding skills to your resume.')
    if similarity < .35:
        tips.append('Tailor your resume to the role: describe relevant projects, responsibilities and measurable results using accurate terminology.')
    if not j:
        tips.append('No catalogued technical skills were detected in this job description. The score uses text similarity only; review requirements manually.')
    if not tips:
        tips.append('Your detected skills align well. Add concrete examples and quantified outcomes where possible, and review nontechnical requirements.')
    shared = Counter(tokens(resume)).keys() & Counter(tokens(job)).keys()
    jc = Counter(tokens(job))
    keywords = sorted(shared, key=lambda t:(-jc[t],t))[:12]
    return {'score':round(score*100,1), 'coverage':None if coverage is None else round(coverage*100,1), 'similarity':round(similarity*100,1), 'matched':matched, 'missing':missing, 'extra':extra, 'categories':categories, 'keywords':keywords, 'tips':tips, 'required_count':len(j), 'resume_count':len(r), 'method':'70% skill coverage + 30% TF-IDF cosine similarity' if j else '100% TF-IDF cosine similarity'}
