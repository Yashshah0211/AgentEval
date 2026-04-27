"""
Evaluator Agent Integration Demo

This script demonstrates how to integrate the evaluator agent with the main agent loop
to provide quality assessment and improvement suggestions for agent responses.
"""

from agent_loop import agent_streamlit_response, detect_category
from evaluator_agent import evaluate_response, format_evaluation_report
import json


def run_agent_with_evaluation(user_input: str, verbose: bool = True) -> dict:
    """
    Run the main agent and evaluate its response.
    
    Args:
        user_input: The user's question
        verbose: Whether to print detailed reports
    
    Returns:
        dict with:
        - question: The original question
        - response: The agent's response
        - tool_used: Which tool was used
        - evaluation: The evaluation results
    """
    
    # Get response from main agent
    print(f"\n🤔 Processing question: {user_input}\n")
    response, category, tool_used = agent_streamlit_response(user_input)
    
    print(f"📌 Category: {category}")
    print(f"🔧 Tool Used: {tool_used}")
    print(f"💬 Agent Response: {response}\n")
    
    # Evaluate the response
    print("🔍 Running Evaluator Agent...\n")
    evaluation = evaluate_response(user_input, response, tool_used=tool_used)
    
    if verbose:
        print(format_evaluation_report(evaluation))
    
    return {
        "question": user_input,
        "category": category,
        "response": response,
        "tool_used": tool_used,
        "evaluation": evaluation
    }


def batch_evaluate(questions: list) -> list:
    """
    Evaluate multiple questions and return structured results.
    
    Args:
        questions: List of question strings
    
    Returns:
        List of evaluation results
    """
    results = []
    for i, question in enumerate(questions, 1):
        print(f"\n{'='*70}")
        print(f"Query {i}/{len(questions)}")
        print(f"{'='*70}")
        
        result = run_agent_with_evaluation(question, verbose=True)
        results.append(result)
    
    return results


def generate_summary_report(results: list) -> str:
    """
    Generate a summary report of multiple evaluations.
    
    Args:
        results: List of evaluation results from batch_evaluate()
    
    Returns:
        Formatted summary report
    """
    if not results:
        return "No results to summarize."
    
    scores = [r['evaluation']['overall_score'] for r in results]
    ratings = [r['evaluation']['quality_rating'] for r in results]
    
    avg_score = sum(scores) / len(scores)
    excellent_count = sum(1 for r in ratings if r == 'Excellent')
    good_count = sum(1 for r in ratings if r == 'Good')
    fair_count = sum(1 for r in ratings if r == 'Fair')
    poor_count = sum(1 for r in ratings if r == 'Poor')
    
    report = f"""
╔══════════════════════════════════════════════════════════════════╗
║                      BATCH EVALUATION SUMMARY                     ║
╚══════════════════════════════════════════════════════════════════╝

📊 STATISTICS
  Total Queries: {len(results)}
  Average Score: {avg_score:.1f}/100
  
  Quality Distribution:
    🌟 Excellent: {excellent_count} ({excellent_count/len(results)*100:.0f}%)
    ✅ Good: {good_count} ({good_count/len(results)*100:.0f}%)
    ⚠️  Fair: {fair_count} ({fair_count/len(results)*100:.0f}%)
    ❌ Poor: {poor_count} ({poor_count/len(results)*100:.0f}%)

📋 DETAILED RESULTS
"""
    
    for i, result in enumerate(results, 1):
        eval_data = result['evaluation']
        report += f"\n  {i}. Q: {result['question'][:60]}{'...' if len(result['question']) > 60 else ''}\n"
        report += f"     Score: {eval_data['overall_score']}/100 ({eval_data['quality_rating']})\n"
        report += f"     Tool: {result['tool_used']}\n"
    
    report += "\n" + "═"*66 + "\n"
    return report


if __name__ == "__main__":
    import sys
    
    # Example usage
    print("🚀 Evaluator Agent Integration Demo\n")
    
    # Single question evaluation
    test_question = "What is the weather in London tomorrow?"
    print("="*70)
    print("SINGLE QUESTION EVALUATION")
    print("="*70)
    result = run_agent_with_evaluation(test_question, verbose=True)
    
    # Optional: Batch evaluation
    # questions = [
    #     "Who won the 2023 FIFA World Cup?",
    #     "What is the capital of India?",
    #     "Weather forecast for New York",
    # ]
    # results = batch_evaluate(questions)
    # print(generate_summary_report(results))
