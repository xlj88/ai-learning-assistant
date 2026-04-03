from flask import Blueprint, request, jsonify, abort
from app.services.user_profile_service import create_profile, get_profile, update_profile, delete_profile
import sys
import traceback

blueprint = Blueprint('user_profile', __name__)

@blueprint.route("/profile", methods=["GET"])
def get_user_profile():
    user_id = request.args.get('user_id', 'default_user')

    profile = get_profile(user_id)
    if not profile:
        return jsonify({
            "message": "用户画像未创建",
            "profile": None
        })

    return jsonify({
        "message": "获取成功",
        "profile": profile.dict()
    })

@blueprint.route("/profile", methods=["POST"])
def create_user_profile():
    try:
        data = request.json
        print(f"[DEBUG] 收到用户画像数据: {data}", flush=True)
        if not data:
            return jsonify({"error": "请求数据为空"}), 400

        user_id = data.get('user_id', 'default_user')

        existing_profile = get_profile(user_id)
        print(f"[DEBUG] existing_profile: {existing_profile}", flush=True)
        if existing_profile:
            profile = update_profile(user_id, data)
            return jsonify({
                "message": "用户画像已更新",
                "profile": profile.dict()
            })

        profile = create_profile(user_id, data)
        return jsonify({
            "message": "用户画像创建成功",
            "profile": profile.dict()
        })
    except Exception as e:
        print(f"[ERROR] 保存用户画像失败: {str(e)}", flush=True)
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500

@blueprint.route("/profile", methods=["PUT"])
def update_user_profile():
    data = request.json
    if not data:
        abort(400, "Invalid request data")
    
    user_id = data.get('user_id', 'default_user')
    
    profile = update_profile(user_id, data)
    if not profile:
        abort(404, "用户画像不存在")
    
    return jsonify({
        "message": "用户画像更新成功",
        "profile": profile.dict()
    })

@blueprint.route("/profile", methods=["DELETE"])
def delete_user_profile():
    user_id = request.args.get('user_id', 'default_user')
    
    success = delete_profile(user_id)
    if not success:
        abort(404, "用户画像不存在")
    
    return jsonify({
        "message": "用户画像删除成功"
    })
