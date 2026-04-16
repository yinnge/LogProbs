"""
从现有的 4groups_fingerprints.json 迁移数据到 PostgreSQL
"""
import sys
import json
from pathlib import Path

sys.path.insert(0, '/app')

from app.database import SessionLocal
from app.models import Model, Probe, Fingerprint


def migrate_4groups_fingerprints():
    """迁移4组基准指纹"""
    db = SessionLocal()

    # JSON文件路径
    json_path = Path("/app/legacy/results/4groups_fingerprints.json")

    if not json_path.exists():
        print(f"⚠️  JSON文件不存在: {json_path}")
        print("  跳过数据迁移")
        return

    try:
        print("开始迁移基准指纹...")

        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        for group_key, group_data in data.items():
            print(f"\n处理 {group_key}...")

            # 只迁移 endpoint_a（官方端点）作为基准
            endpoint = group_data["endpoint_a"]

            # 检查模型是否已存在
            existing_model = db.query(Model).filter_by(
                model_id=endpoint["model_id"],
                vendor=endpoint["name"]
            ).first()

            if existing_model:
                print(f"  跳过已存在的模型: {endpoint['model_id']}")
                continue

            # 创建模型记录
            model = Model(
                model_name=group_data["group_name"],
                model_id=endpoint["model_id"],
                vendor=endpoint["name"],
                endpoint=endpoint["base_url"],
                version="2026-03-30"  # 迁移时的版本标记
            )
            db.add(model)
            db.flush()

            print(f"  ✓ 创建模型: {model.model_name} ({model.vendor})")

            # 迁移指纹数据
            fingerprint_count = 0
            for probe_id, probe_data in group_data["probes"].items():
                # 查找探针
                probe = db.query(Probe).filter_by(probe_id=probe_id).first()
                if not probe:
                    print(f"  ⚠️  探针不存在: {probe_id}，跳过")
                    continue

                # 创建指纹记录
                fp_a = probe_data["fingerprint_a"]

                fingerprint = Fingerprint(
                    model_id=model.id,
                    probe_id=probe.id,
                    response=fp_a.get("response", ""),
                    token_count=fp_a.get("token_count", 0),
                    tokens=fp_a.get("tokens", []),
                    success=fp_a.get("success", True),
                    error_message=fp_a.get("error")
                )
                db.add(fingerprint)
                fingerprint_count += 1

            print(f"  ✓ 创建 {fingerprint_count} 个指纹记录")

        db.commit()
        print("\n✓ 基准指纹迁移完成")

    except Exception as e:
        db.rollback()
        print(f"\n✗ 迁移失败: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    migrate_4groups_fingerprints()
