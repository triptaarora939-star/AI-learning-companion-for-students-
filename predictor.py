def predict_status(score):
    """Transparent baseline: classify a quiz percentage using simple thresholds."""
    if score < 40:
        return "Needs revision", "The score is below 40%; revisit the core concepts and try another quiz."
    if score < 70:
        return "Needs practice", "Practise more examples and review mistakes before retaking the quiz."
    if score < 85:
        return "Almost ready", "You have a reasonable base; try a revision quiz to strengthen recall."
    return "Good understanding", "You scored well; consider moving to the next topic while revisiting this later."

def build_learning_plan(results):
    """Use each topic's latest quiz result to create a simple revision plan."""
    latest = {}
    for row in results:
        latest[(row["subject"], row["topic"])] = row
    plan = []
    for (subject, topic), row in latest.items():
        status, reason = predict_status(float(row["percentage"]))
        if row["percentage"] < 85:
            plan.append({
                "subject": subject, "topic": topic, "latest_score": row["percentage"],
                "status": status, "reason": reason
            })
    return sorted(plan, key=lambda x: x["latest_score"])
