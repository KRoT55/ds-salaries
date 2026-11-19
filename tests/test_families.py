import pytest

from ds_salaries.families import family


@pytest.mark.parametrize("title,fam", [
    ("Data Scientist", "Data Scientist"), ("Machine Learning Engineer", "ML / AI Engineer"),
    ("AI Engineer", "ML / AI Engineer"), ("Research Scientist", "Research"),
    ("Applied Scientist", "Research"), ("Data Engineer", "Data Engineer"),
    ("Analytics Engineer", "Data Engineer"), ("Data Analyst", "Data / BI Analyst"),
    ("BI Developer", "Data / BI Analyst"), ("Software Engineer", "Software / Platform"),
    ("Engineer", "Software / Platform"), ("Head of Data", "Management"),
    ("Data Analytics Manager", "Management"), ("Consultant", "Other"),
])
def test_family(title, fam):
    assert family(title) == fam
