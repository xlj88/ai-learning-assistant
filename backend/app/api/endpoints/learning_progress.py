from flask import Blueprint, request, jsonify, abort
import sys
import traceback
from app.services.learning_progress_service import (
    parse_plan_to_tasks, 
    get_plan, 
    get_user_plans, 
    update_task_progress, 
    get_progress_stats
)
from app.services.knowledge_recommendation_service import (
    get_recommended_knowledge, 
    get_plan_recommendations
)
from app.services.plan_adjustment_service import (
    analyze_progress_pattern,
    generate_adjustment_suggestions,
    adjust_plan_times,
    get_next_day_tasks,
    should_regenerate_plan
)
from app.services.learning_evaluation_service import (
    calculate_learning_effectiveness,
    generate_learning_report,
    get_weekly_summary
)

blueprint = Blueprint('learning_progress', __name__)

@blueprint.route("/save", methods=["POST"])
def save_learning_plan():
    try:
        data = request.json
        print(f"[DEBUG] 保存学习计划数据: {data}", flush=True)
        if not data:
            return jsonify({"error": "请求数据为空"}), 400
        
        plan_text = data.get("plan_text")
        course = data.get("course")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        user_id = data.get("user_id", "default_user")
        
        if not plan_text or not course or not start_date or not end_date:
            return jsonify({"error": "plan_text, course, start_date, and end_date 都是必填项"}), 400
        
        plan = parse_plan_to_tasks(plan_text, course, start_date, end_date, user_id)
        return jsonify({
            "message": "学习计划保存成功",
            "plan": plan.dict()
        })
    except Exception as e:
        print(f"[ERROR] 保存学习计划失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/<plan_id>", methods=["GET"])
def get_learning_plan(plan_id):
    plan = get_plan(plan_id)
    if not plan:
        abort(404, "学习计划不存在")
    
    return jsonify({
        "plan": plan.dict()
    })

@blueprint.route("/user/<user_id>", methods=["GET"])
def get_user_learning_plans(user_id):
    plans = get_user_plans(user_id)
    return jsonify({
        "plans": [plan.dict() for plan in plans]
    })

@blueprint.route("/progress", methods=["POST"])
def update_progress():
    try:
        data = request.json
        print(f"[DEBUG] 更新进度数据: {data}", flush=True)
        if not data:
            return jsonify({"error": "请求数据为空"}), 400
        
        plan_id = data.get("plan_id")
        task_id = data.get("task_id")
        status = data.get("status")
        actual_time = data.get("actual_time")
        feedback = data.get("feedback")
        
        if not plan_id or not task_id or not status:
            return jsonify({"error": "plan_id, task_id, and status 都是必填项"}), 400
        
        if status not in ["completed", "skipped", "pending"]:
            return jsonify({"error": "status 必须是 'completed', 'skipped', 或 'pending'"}), 400
        
        plan = update_task_progress(plan_id, task_id, status, actual_time, feedback)
        if not plan:
            return jsonify({"error": "学习计划不存在"}), 404
        
        return jsonify({
            "message": "进度更新成功",
            "plan": plan.dict()
        })
    except Exception as e:
        print(f"[ERROR] 更新进度失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/stats/<plan_id>", methods=["GET"])
def get_stats(plan_id):
    try:
        stats = get_progress_stats(plan_id)
        if not stats:
            return jsonify({"error": "学习计划不存在"}), 404
        
        return jsonify({
            "stats": stats
        })
    except Exception as e:
        print(f"[ERROR] 获取统计失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/recommendations/<plan_id>", methods=["GET"])
def get_knowledge_recommendations(plan_id):
    try:
        plan = get_plan(plan_id)
        if not plan:
            return jsonify({"error": "学习计划不存在"}), 404
        
        recommendations = get_plan_recommendations([task.dict() for task in plan.tasks])
        return jsonify({
            "plan_id": plan_id,
            "recommendations": recommendations
        })
    except Exception as e:
        print(f"[ERROR] 获取知识推荐失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/recommendations/task", methods=["POST"])
def get_task_recommendations():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "请求数据为空"}), 400
        
        title = data.get("title", "")
        description = data.get("description", "")
        limit = data.get("limit", 3)
        
        recommendations = get_recommended_knowledge(title, description, limit)
        return jsonify({
            "recommendations": recommendations
        })
    except Exception as e:
        print(f"[ERROR] 获取任务推荐失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/analysis/<plan_id>", methods=["GET"])
def get_plan_analysis(plan_id):
    try:
        analysis = analyze_progress_pattern(plan_id)
        if not analysis:
            return jsonify({"error": "学习计划不存在"}), 404
        
        return jsonify({
            "analysis": analysis
        })
    except Exception as e:
        print(f"[ERROR] 获取分析失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/suggestions/<plan_id>", methods=["GET"])
def get_adjustment_suggestions(plan_id):
    try:
        suggestions = generate_adjustment_suggestions(plan_id)
        return jsonify({
            "plan_id": plan_id,
            "suggestions": suggestions
        })
    except Exception as e:
        print(f"[ERROR] 获取调整建议失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/adjust/<plan_id>", methods=["POST"])
def adjust_plan(plan_id):
    try:
        data = request.json or {}
        ratio = data.get("ratio")
        
        adjusted_plan = adjust_plan_times(plan_id, ratio)
        if not adjusted_plan:
            return jsonify({"error": "学习计划不存在或无法调整"}), 404
        
        return jsonify({
            "message": "计划已调整",
            "plan": adjusted_plan
        })
    except Exception as e:
        print(f"[ERROR] 调整计划失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/next-tasks/<plan_id>", methods=["GET"])
def get_next_tasks(plan_id):
    try:
        count = request.args.get("count", 3, type=int)
        tasks = get_next_day_tasks(plan_id, count)
        
        return jsonify({
            "plan_id": plan_id,
            "next_tasks": tasks
        })
    except Exception as e:
        print(f"[ERROR] 获取下一任务失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/check-regenerate/<plan_id>", methods=["GET"])
def check_regenerate(plan_id):
    try:
        should_regen, reason = should_regenerate_plan(plan_id)
        
        return jsonify({
            "plan_id": plan_id,
            "should_regenerate": should_regen,
            "reason": reason
        })
    except Exception as e:
        print(f"[ERROR] 检查重新生成失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/effectiveness/<plan_id>", methods=["GET"])
def get_effectiveness(plan_id):
    try:
        effectiveness = calculate_learning_effectiveness(plan_id)
        if not effectiveness:
            return jsonify({"error": "学习计划不存在或无数据"}), 404
        
        return jsonify({
            "effectiveness": effectiveness
        })
    except Exception as e:
        print(f"[ERROR] 获取效果评估失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/report/<plan_id>", methods=["GET"])
def get_report(plan_id):
    try:
        report = generate_learning_report(plan_id)
        if not report:
            return jsonify({"error": "学习计划不存在或无数据"}), 404
        
        return jsonify({
            "report": report
        })
    except Exception as e:
        print(f"[ERROR] 获取报告失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/weekly-summary/<plan_id>", methods=["GET"])
def get_weekly(plan_id):
    try:
        summary = get_weekly_summary(plan_id)
        if not summary:
            return jsonify({"error": "学习计划不存在或无数据"}), 404
        
        return jsonify({
            "summary": summary
        })
    except Exception as e:
        print(f"[ERROR] 获取周总结失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500