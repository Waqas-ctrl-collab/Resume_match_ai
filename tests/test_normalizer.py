from src.matcher.taxonomy.normalizer import extract_skills


def test_python_and_react():

    result = extract_skills("Python and React")

    assert result["canonical_skills"] == ["python", "react"]


def test_cpp_and_csharp():

    result = extract_skills("I know C++ and C#")

    assert result["canonical_skills"] == ["cpp", "csharp"]


def test_google_false_positive():

    result = extract_skills("Google and Microsoft")

    assert result["canonical_skills"] == []



def test_nodejs_and_reactjs():
    result = extract_skills("React.js and Node.js")
    assert result["canonical_skills"] == ["nodejs", "react"]


def test_empty_text():
    result = extract_skills("")
    assert result["canonical_skills"] == []


def test_python_with_pytest():
    result = extract_skills("I use pytest for Python testing")
    assert result["canonical_skills"] == ["python"]


def test_r_programming():
    result = extract_skills("I have experience in R programming")
    assert result["canonical_skills"] == ["r"]


def test_r_and_b_false_positive():
    result = extract_skills("I like R&B music")
    assert result["canonical_skills"] == []


def test_r_with_programming_context():
    result = extract_skills("I know R, programming is interesting")
    assert result["canonical_skills"] == ["r"]


def test_r_language():
    result = extract_skills("I use R language for data analysis")
    assert result["canonical_skills"] == ["r"]


def test_r_experience():
    result = extract_skills("I have experience in R")
    assert result["canonical_skills"] == ["r"]


def test_go_to_school_false_positive():
    result = extract_skills("I want to go to school")
    assert result["canonical_skills"] == []


def test_go_language():
    result = extract_skills("I use Go language for backend development")
    assert result["canonical_skills"] == ["go"]


def test_go_developer():
    result = extract_skills("Go developer")
    assert result["canonical_skills"] == ["go"]


def test_google_sheets_false_positive():
    result = extract_skills("Google Sheets and good leadership")
    assert result["canonical_skills"] == []


def test_duplicate_skills():
    result = extract_skills("Python and Python")
    assert result["canonical_skills"] == ["python"]


def test_raw_matched_alias():
    result = extract_skills("PYTHON and REACT")
    assert result["matched_aliases"] == ["PYTHON", "REACT"]


def test_dotnet_matching():
    result = extract_skills("I develop applications using .NET")
    assert "dotnet" in result["canonical_skills"]
