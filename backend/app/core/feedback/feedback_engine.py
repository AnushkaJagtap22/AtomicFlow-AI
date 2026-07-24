from typing import Dict, List
from datetime import datetime
import structlog

logger = structlog.get_logger()
_engine = None

class FeedbackEngine:
    def __init__(self):
        self._patterns: List[Dict] = []
        self._history: List[Dict] = []

    def record_execution(self, task_id: str, intent: Dict, skills_used: List[str],
                          cost: float, latency: int, success: bool, quality_score: float = None):
        record = {"task_id": task_id, "skills": skills_used, "cost_usd": cost, "latency_ms": latency,
                  "success": success, "quality_score": quality_score or (0.9 if success else 0.3),
                  "timestamp": datetime.utcnow().isoformat()}
        self._history.append(record)
        self._update_patterns(record)

    def _update_patterns(self, record: Dict):
        key = "|".join(sorted(record["skills"]))
        for p in self._patterns:
            if p["skill_key"] == key:
                n = p["count"]
                p["avg_cost"] = (p["avg_cost"] * n + record["cost_usd"]) / (n + 1)
                p["avg_latency"] = (p["avg_latency"] * n + record["latency_ms"]) / (n + 1)
                p["count"] += 1; p["last_used"] = record["timestamp"]
                return
        self._patterns.append({"skill_key": key, "skills": record["skills"], "count": 1,
                                "avg_cost": record["cost_usd"], "avg_latency": record["latency_ms"],
                                "success_rate": 1.0 if record["success"] else 0.0, "last_used": record["timestamp"]})

    def get_recommendations(self, intent: str, limit: int = 5) -> List[Dict]:
        intent_lower = intent.lower()
        scored = [{**p, "relevance_score": sum(1 for s in p["skills"] if s.lower() in intent_lower) * p["success_rate"]} for p in self._patterns]
        return sorted(scored, key=lambda x: -x["relevance_score"])[:limit]

    def get_all_patterns(self) -> List[Dict]:
        return sorted(self._patterns, key=lambda p: -p["count"])

    def get_stats(self) -> Dict:
        total = len(self._history)
        if not total:
            return {
                "total_executions": 0, "successful_executions": 0,
                "success_rate": 0.0, "avg_cost_usd": 0.0,
                "avg_latency_ms": 0, "unique_patterns": 0,
            }
        successful = sum(1 for e in self._history if e["success"])
        return {
            "total_executions": total,
            "successful_executions": successful,
            "success_rate": round(successful / total, 3),
            "avg_cost_usd": round(sum(e["cost_usd"] for e in self._history) / total, 6),
            "avg_latency_ms": round(sum(e["latency_ms"] for e in self._history) / total),
            "unique_patterns": len(self._patterns),
        }


def get_feedback_engine() -> FeedbackEngine:
    global _engine
    if _engine is None:
        _engine = FeedbackEngine()
    return _engine
