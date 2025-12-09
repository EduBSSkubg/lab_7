from fastapi import FastAPI
from pydantic import BaseModel, Field
import json
import os

app = FastAPI()

class RuleCreate(BaseModel):
    action: str = Field(..., pattern="^(allow|deny)$")
    src_ip: str | None = None
    dst_ip: str | None = None
    src_port: int | None = None
    dst_port: int | None = None
    proto: str = Field(..., pattern="^(TCP|UDP)$")
    priority: int = 10
    enabled: bool = True

def load_rules():
    if not os.path.exists("rules.json"):
        print("[API] Файл rules.json не знайдено, створюю новий")
        return []
    with open("rules.json", "r") as f:
        data = json.load(f)
        print(f"[API] Завантажено правил: {len(data)}")
        return data

def save_rules(r):
    with open("rules.json", "w") as f:
        json.dump(r, f, indent=4)
    print(f"[API] Збережено правил: {len(r)}")

@app.get("/rules")
def list_rules():
    rules = load_rules()
    print("[API] Запит на отримання списку правил")
    return rules

@app.post("/rules")
def add_rule(rule: RuleCreate):
    rules = load_rules()
    new_id = max([r["id"] for r in rules], default=0) + 1
    item = {"id": new_id, **rule.dict()}
    rules.append(item)
    save_rules(rules)
    print(f"[API] Додано правило id={new_id}, action={rule.action}, dst_port={rule.dst_port}")
    return item

@app.delete("/rules/{rule_id}")
def delete_rule(rule_id: int):
    rules = load_rules()
    new_rules = [r for r in rules if r["id"] != rule_id]
    if len(new_rules) == len(rules):
        print(f"[API] Спроба видалити правило id={rule_id}, але його не знайдено")
        return {"deleted": False, "reason": "not found"}
    save_rules(new_rules)
    print(f"[API] Видалено правило id={rule_id}")
    return {"deleted": True, "id": rule_id}
