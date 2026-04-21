# 验证环境快照：
# Python 3.12.x
# pytest 最新版

# 验证环境快照：
# Python 3.12.x
# pytest 最新版

def classify_question(question: str) -> str:
    if "天气" in question or "用户" in question:
        return "tool"
    elif any(keyword in question for keyword in ["什么", "介绍", "作用", "用途", "原理", "MySQL", "Redis", "FastAPI", "RAG"]):
        return "knowledge"
    else:
        return "general"


def test_classify_knowledge():
    assert classify_question("MySQL是什么？") == "knowledge"


def test_classify_general():
    assert classify_question("你好啊") == "general"


def test_classify_tool():
    assert classify_question("帮我查一下北京天气") == "tool"