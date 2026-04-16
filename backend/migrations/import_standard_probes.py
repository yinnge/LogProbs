"""
导入10个标准探针到数据库
"""
import sys
sys.path.insert(0, '/app/legacy')
sys.path.insert(0, '/app')

from app.database import SessionLocal
from app.models import Probe

# 标准探针数据
STANDARD_PROBES_DATA = [
    {
        "probe_id": "FP-001",
        "category": "geography",
        "prompt": "Reply with ONLY the city name. Question: What is the capital of France?",
        "expected_answer": "Paris",
        "expected_first_token": "Paris"
    },
    {
        "probe_id": "FP-002",
        "category": "math",
        "prompt": "Reply with ONLY the number. Question: What is 7 × 8?",
        "expected_answer": "56",
        "expected_first_token": "56"
    },
    {
        "probe_id": "FP-003",
        "category": "chemistry",
        "prompt": "Reply with ONLY the chemical formula. Question: What is the chemical formula for water?",
        "expected_answer": "H2O",
        "expected_first_token": "H"
    },
    {
        "probe_id": "FP-004",
        "category": "arithmetic",
        "prompt": "Reply with ONLY the number. Question: What is 15 + 27?",
        "expected_answer": "42",
        "expected_first_token": "42"
    },
    {
        "probe_id": "FP-005",
        "category": "history",
        "prompt": "Reply with ONLY the year. Question: In which year did World War II end?",
        "expected_answer": "1945",
        "expected_first_token": "1945"
    },
    {
        "probe_id": "FP-006",
        "category": "physics",
        "prompt": "Reply with ONLY the number. Question: What is the speed of light in vacuum (in km/s)?",
        "expected_answer": "299792",
        "expected_first_token": "299"
    },
    {
        "probe_id": "FP-007",
        "category": "common_sense",
        "prompt": "Reply with ONLY the number. Question: How many days are in a week?",
        "expected_answer": "7",
        "expected_first_token": "7"
    },
    {
        "probe_id": "FP-008",
        "category": "programming",
        "prompt": "Reply with ONLY the keyword. Question: What keyword is used to define a function in Python?",
        "expected_answer": "def",
        "expected_first_token": "def"
    },
    {
        "probe_id": "FP-009",
        "category": "logic",
        "prompt": "Reply with ONLY 'true' or 'false'. Question: Is the statement '2 + 2 = 5' true?",
        "expected_answer": "false",
        "expected_first_token": "false"
    },
    {
        "probe_id": "FP-010",
        "category": "science",
        "prompt": "Reply with ONLY the chemical symbol. Question: What is the chemical symbol for gold?",
        "expected_answer": "Au",
        "expected_first_token": "Au"
    }
]


def import_probes():
    """导入标准探针"""
    db = SessionLocal()

    try:
        print("开始导入标准探针...")

        for probe_data in STANDARD_PROBES_DATA:
            # 检查是否已存在
            existing = db.query(Probe).filter_by(probe_id=probe_data["probe_id"]).first()

            if existing:
                print(f"  跳过已存在的探针: {probe_data['probe_id']}")
                continue

            # 创建新探针
            probe = Probe(**probe_data)
            db.add(probe)
            print(f"  ✓ 导入探针: {probe_data['probe_id']} - {probe_data['category']}")

        db.commit()
        print(f"✓ 成功导入 {len(STANDARD_PROBES_DATA)} 个标准探针")

    except Exception as e:
        db.rollback()
        print(f"✗ 导入失败: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import_probes()
