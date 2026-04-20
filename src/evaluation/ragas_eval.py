"""
RAGAS Evaluation Module
Evaluates the quality of your RAG pipeline using key metrics:
- Faithfulness: Is the answer grounded in the retrieved context?
- Answer Relevancy: Is the answer relevant to the question?
- Context Precision: Are retrieved chunks actually useful?
- Context Recall: Did we retrieve all necessary info?
"""

import os
import json
from datetime import datetime
from src.generation.answer import answer_question
from src.retrieval.retriever import retrieve, format_context


# Sample eval questions for a codebase
DEFAULT_EVAL_QUESTIONS = [
    "How does authentication work in this codebase?",
    "Where is the database connection initialized?",
    "How are errors handled in the API?",
    "What is the entry point of this application?",
    "How is routing configured?",
]


def run_simple_evaluation(questions: list[str] = None) -> dict:
    """
    Run a simple evaluation without RAGAS (no extra deps needed).
    Checks: retrieval quality, answer length, source coverage.
    """
    if questions is None:
        questions = DEFAULT_EVAL_QUESTIONS

    results = []
    print(f"🧪 Running evaluation on {len(questions)} questions...\n")

    for i, question in enumerate(questions, 1):
        print(f"  [{i}/{len(questions)}] {question[:60]}...")

        try:
            result = answer_question(question)
            chunks = result["sources"]

            # Simple quality metrics
            eval_result = {
                "question": question,
                "answer_length": len(result["answer"]),
                "num_sources": len(chunks),
                "avg_relevance": round(
                    sum(c["relevance_score"] for c in chunks) / len(chunks), 3
                ) if chunks else 0,
                "top_source": chunks[0]["file"] if chunks else "none",
                "top_relevance": chunks[0]["relevance_score"] if chunks else 0,
                "tokens_used": result["tokens_used"],
                "has_file_reference": any(
                    c["file"] in result["answer"] for c in chunks
                ),
                "answer_preview": result["answer"][:200] + "...",
            }
            results.append(eval_result)

        except Exception as e:
            results.append({
                "question": question,
                "error": str(e),
                "answer_length": 0,
                "avg_relevance": 0,
            })

    # Summary stats
    valid_results = [r for r in results if "error" not in r]
    summary = {
        "total_questions": len(questions),
        "successful": len(valid_results),
        "avg_relevance_score": round(
            sum(r["avg_relevance"] for r in valid_results) / len(valid_results), 3
        ) if valid_results else 0,
        "avg_sources_retrieved": round(
            sum(r["num_sources"] for r in valid_results) / len(valid_results), 1
        ) if valid_results else 0,
        "avg_tokens_per_query": round(
            sum(r["tokens_used"] for r in valid_results) / len(valid_results)
        ) if valid_results else 0,
        "file_reference_rate": round(
            sum(1 for r in valid_results if r.get("has_file_reference", False)) / len(valid_results), 2
        ) if valid_results else 0,
        "timestamp": datetime.now().isoformat(),
    }

    # Save results
    os.makedirs("./data", exist_ok=True)
    output = {"summary": summary, "results": results}
    with open("./data/eval_results.json", "w") as f:
        json.dump(output, f, indent=2)

    print(f"\n📊 Evaluation Complete!")
    print(f"  ✅ Avg Relevance Score: {summary['avg_relevance_score']}")
    print(f"  📁 Avg Sources Retrieved: {summary['avg_sources_retrieved']}")
    print(f"  🔗 File Reference Rate: {summary['file_reference_rate'] * 100:.0f}%")
    print(f"  🔤 Avg Tokens/Query: {summary['avg_tokens_per_query']}")
    print(f"  💾 Saved to ./data/eval_results.json")

    return output


def load_eval_results() -> dict:
    """Load previously saved evaluation results."""
    path = "./data/eval_results.json"
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}
