"""Map ~420 free-text job titles to a handful of role families.

Order matters: the first matching rule wins, so specific patterns come first
("machine learning engineer" before "engineer").
"""
import re

RULES = [
    ("Management", r"\b(head|director|vp|vice president|chief|manager|lead|principal)\b"),
    ("Research", r"research|applied scientist|(?<!data )scientist"),
    ("ML / AI Engineer", r"machine learning|\bml\b|\bai\b|deep learning|computer vision|nlp|mlops|llm"),
    ("Data Scientist", r"data scien|decision scien|quantitative|statistic"),
    ("Data Engineer", r"data engineer|analytics engineer|etl|big data|data architect|data modeler|"
                      r"data infrastructure|database|data platform"),
    ("Data / BI Analyst", r"analyst|business intelligence|\bbi\b|analytics|insight|reporting"),
    ("Software / Platform", r"software|developer|backend|frontend|full ?stack|devops|platform|"
                            r"cloud|site reliability|systems engineer|solutions? (architect|engineer)|"
                            r"^engineer$|^architect$"),
]
_COMPILED = [(fam, re.compile(p, re.I)) for fam, p in RULES]


def family(title: str) -> str:
    t = str(title).strip()
    for fam, rx in _COMPILED:
        if rx.search(t):
            return fam
    return "Other"
